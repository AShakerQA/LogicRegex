using System.Diagnostics;
using System.Globalization;
using System.Net;
using System.Text.RegularExpressions;
using LogicRegex.Extensions.Core;
using Microsoft.Azure.Workflows.ServiceProviders.Abstractions;
using Microsoft.WindowsAzure.ResourceStack.Common.Collections;
using Newtonsoft.Json.Linq;

namespace LogicRegex.Extensions;

[ServiceOperationsProvider(Id = ServiceId, Name = ServiceName)]
public sealed partial class LogicRegexServiceOperationsProvider : IServiceOperationsProvider
{
    public const string ServiceName = "LogicRegex";
    public const string ServiceId = "/serviceProviders/" + ServiceName;
    public const string MatchOperation = "matchRegex";
    private const string LimitKey = "maxTextLength";

    public string GetBindingConnectionInformation(string operationId, InsensitiveDictionary<JToken> connectionParameters)
        => throw new NotSupportedException("LogicRegex has no trigger bindings.");

    public Task<ServiceOperationResponse> InvokeOperation(
        string operationId,
        InsensitiveDictionary<JToken> connectionParameters,
        ServiceOperationRequest serviceOperationRequest)
    {
        return Task.FromResult(Execute(operationId, connectionParameters, serviceOperationRequest));
    }

    private static ServiceOperationResponse Execute(
        string operationId, InsensitiveDictionary<JToken>? connection, ServiceOperationRequest? request)
    {
        long start = Stopwatch.GetTimestamp();
        if (!string.Equals(operationId, MatchOperation, StringComparison.OrdinalIgnoreCase))
        {
            return Failure("OperationNotSupported", "Unknown LogicRegex action.");
        }

        var inputs = request?.Parameters;
        if (connection is null || !connection.TryGetValue(LimitKey, out var limit) ||
            limit?.Type is not (JTokenType.Integer or JTokenType.String) ||
            !int.TryParse(limit.ToString(), NumberStyles.None, CultureInfo.InvariantCulture, out var maximum) ||
            maximum is < 1 or > PatternMatcher.MaxTextLength)
        {
            return Failure("InvalidInput", "Set the connection text limit between 1 and 65536.");
        }

        if (inputs is null || !inputs.TryGetValue("text", out var input) ||
            input?.Type != JTokenType.String || input.Value<string>() is not { } text ||
            !inputs.TryGetValue("pattern", out var expression) ||
            expression?.Type != JTokenType.String || expression.Value<string>() is not { Length: > 0 } pattern)
        {
            return Failure("InvalidInput", "Provide string text and a non-empty pattern.");
        }

        bool caseSensitive = true;
        if (inputs.TryGetValue("caseSensitive", out var option))
        {
            if (option?.Type != JTokenType.Boolean)
            {
                return Failure("InvalidInput", "Case sensitive must be a boolean.");
            }
            caseSensitive = option.Value<bool>();
        }

        if (text.Length > maximum || pattern.Length > PatternMatcher.MaxPatternLength)
        {
            return Failure("LimitExceeded", "Text or pattern exceeds its length limit.");
        }

        // Regex exceptions may contain both the expression and the source text.
        try
        {
            bool match = PatternMatcher.IsMatch(text, pattern, caseSensitive);
            if (Stopwatch.GetElapsedTime(start) > TimeSpan.FromSeconds(2))
            {
                return Timeout();
            }
            return new ServiceOperationResponse(new JObject { ["isMatch"] = match }, HttpStatusCode.OK);
        }
        catch (RegexParseException)
        {
            return Failure("InvalidPattern", "Correct the regular expression syntax.");
        }
        catch (RegexMatchTimeoutException)
        {
            return Timeout();
        }
        catch (Exception ex) when (ex is not (OperationCanceledException or OutOfMemoryException))
        {
            return Failure("InternalError", "Matching could not complete.", HttpStatusCode.InternalServerError);
        }
    }

    private static ServiceOperationResponse Timeout() =>
        Failure("MatchTimeout", "Matching exceeded the time limit.");

    private static ServiceOperationResponse Failure(
        string code, string message, HttpStatusCode status = HttpStatusCode.BadRequest) =>
        new(new JObject { ["error"] = new JObject { ["code"] = code, ["message"] = message } }, status);
}
