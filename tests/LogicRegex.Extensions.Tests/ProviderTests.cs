using System.Globalization;
using System.Net;
using System.Reflection;
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Host.Config;
using Microsoft.Azure.WebJobs.Hosting;
using Microsoft.Azure.Workflows.ServiceProviders.Abstractions;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.WindowsAzure.ResourceStack.Common.Collections;
using Microsoft.WindowsAzure.ResourceStack.Common.Swagger.Entities;
using Newtonsoft.Json.Linq;
using Xunit;

namespace LogicRegex.Extensions.Tests;

public sealed class ProviderTests
{
    private const string ServiceId = "/serviceProviders/logicRegex";
    private const string Action = "matchRegex";
    private readonly LogicRegexServiceOperationsProvider provider = new();

    [Fact]
    public async Task WebJobsStartupRegistersAnInvocableAction()
    {
        var assembly = typeof(LogicRegexStartup).Assembly;
        Assert.Contains(assembly.GetCustomAttributes<WebJobsStartupAttribute>(),
            startup => startup.WebJobsStartupType == typeof(LogicRegexStartup));

        var builder = new TestBuilder();
        builder.Services.AddSingleton<ServiceOperationsProvider>();
        new LogicRegexStartup().Configure(builder);
        using var services = builder.Services.BuildServiceProvider();
        Assert.Single(services.GetServices<IExtensionConfigProvider>().OfType<LogicRegexExtension>());

        var registry = services.GetRequiredService<ServiceOperationsProvider>();
        Assert.True(registry.ContainsService("logicRegex"));
        Assert.True(registry.ContainsServiceOperation("logicRegex", Action));
        var action = registry.GetServiceOperationUsingOperationId(ServiceId, Action, expandManifest: true);
        Assert.NotNull(action);
        Assert.Equal(Action, action.Name);
        Assert.NotNull(action.Properties.Manifest);
        var registered = registry.LoadServiceOperationsProvider(ServiceId);
        Assert.IsType<LogicRegexServiceOperationsProvider>(registered);
        using var response = await registered.InvokeOperation(Action, Limit(100), Request("report.csv", @"\.csv\z"));
        Assert.Equal(HttpStatusCode.OK, response.HttpStatus);
        Assert.Equal(new JValue(true), response.Body["isMatch"]);
    }

    [Fact]
    public void DesignerAdvertisesOneActionWithTypedInputsAndOutput()
    {
        var service = provider.GetService();
        Assert.Equal(ServiceId, service.Id);
        Assert.Equal("logicRegex", service.Name);
        Assert.Equal("LogicRegex", service.Properties.DisplayName);
        Assert.Equal(new[] { ApiCapability.Actions }, service.Properties.Capabilities);
        var connection = Assert.IsType<ConnectionParameters>(service.Properties.ConnectionParameters);
        Assert.Null(connection.ConnectionString);
        var parameter = Assert.Single(connection.AdditionalParameters);
        Assert.Equal("maxTextLength", parameter.Key);
        Assert.Equal(ConnectionStringType.IntegerType, parameter.Value.Type);
        Assert.Equal("true", parameter.Value.UIDefinition.Constraints.Required);

        var summary = Assert.Single(provider.GetOperations(expandManifest: false));
        Assert.Equal(Action, summary.Id);
        Assert.Equal(OperationType.ServiceProvider, summary.Properties.OperationType);
        Assert.Null(summary.Properties.Manifest);

        var operation = Assert.Single(provider.GetOperations(expandManifest: true));
        Assert.Equal(Action, operation.Id);
        var manifest = Assert.IsType<ServiceOperationManifest>(operation.Properties.Manifest);
        Assert.Equal(ConnectionReferenceKeyFormat.ServiceProvider, manifest.ConnectionReference.ReferenceKeyFormat);
        Assert.Equal(new[] { InputsLocation.Inputs, InputsLocation.Parameters }, manifest.InputsLocation);
        Assert.Equal(new[] { "pattern", "text" }, manifest.Inputs.Required.Order(StringComparer.Ordinal));
        var inputs = manifest.Inputs.Properties;
        Assert.Equal(SwaggerSchemaType.String, inputs["text"].Type);
        Assert.Equal(SwaggerSchemaType.String, inputs["pattern"].Type);
        Assert.Equal(SwaggerSchemaType.Boolean, inputs["caseSensitive"].Type);
        var body = manifest.Outputs.Properties["body"];
        Assert.Equal(SwaggerSchemaType.Object, body.Type);
        Assert.Equal("isMatch", Assert.Single(body.Required));
        Assert.Equal(SwaggerSchemaType.Boolean, body.Properties["isMatch"].Type);
    }

    [Theory]
    [InlineData("REPORT_20261228.csv", @"^REPORT_[0-9]{8}\.csv\z", null, true)]
    [InlineData("REPORT_20261228.csv\n", @"\.csv\z", true, false)]
    [InlineData("REPORT_20261228.csv", "report", null, false)]
    [InlineData("REPORT_20261228.csv", "report", false, true)]
    [InlineData("prefix-123-suffix", "[0-9]+", true, true)]
    [InlineData("", "^$", null, true)]
    public async Task MatchReturnsOnlyABoolean(string text, string pattern, bool? caseSensitive, bool expected)
    {
        var request = Request(text, pattern);
        if (caseSensitive.HasValue)
        {
            request.Parameters["caseSensitive"] = caseSensitive.Value;
        }

        using var response = await provider.InvokeOperation(Action, Limit(65536), request);
        Assert.Equal(HttpStatusCode.OK, response.HttpStatus);
        Assert.True(JToken.DeepEquals(new JObject { ["isMatch"] = expected }, response.Body));
    }

    [Fact]
    public async Task CaseInsensitiveMatchUsesInvariantCulture()
    {
        var original = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("tr-TR");
            var request = Request("I", "i");
            request.Parameters["caseSensitive"] = false;
            using var response = await provider.InvokeOperation(Action, Limit(1), request);
            Assert.Equal(new JValue(true), response.Body["isMatch"]);
        }
        finally
        {
            CultureInfo.CurrentCulture = original;
        }
    }

    [Theory]
    [InlineData("text", null)]
    [InlineData("text", "null")]
    [InlineData("text", "12")]
    [InlineData("pattern", null)]
    [InlineData("pattern", "\"\"")]
    [InlineData("pattern", "[]")]
    [InlineData("caseSensitive", "\"false\"")]
    [InlineData("caseSensitive", "null")]
    public async Task MissingOrMistypedInputsAreRejected(string field, string? json)
    {
        var request = Request("private-text", "private-pattern");
        if (json is null)
            request.Parameters.Remove(field);
        else
            request.Parameters[field] = JToken.Parse(json);
        await ExpectFailure("InvalidInput", request, Limit(100));
    }

    [Theory]
    [InlineData(null)]
    [InlineData("null")]
    [InlineData("0")]
    [InlineData("65537")]
    [InlineData("1.5")]
    [InlineData("true")]
    [InlineData("\"private-limit\"")]
    public async Task InvalidConnectionCannotDisableTheLimit(string? json)
    {
        var connection = json is null ? new InsensitiveDictionary<JToken>() : Limit(JToken.Parse(json));
        await ExpectFailure("InvalidInput", Request("a", "a"), connection);
    }

    [Theory]
    [InlineData("2")]
    [InlineData("\"2\"")]
    public async Task ConnectionLimitCountsUtf16Units(string json)
    {
        var connection = Limit(JToken.Parse(json));
        using var response = await provider.InvokeOperation(Action, connection, Request("😀", "."));
        Assert.Equal(HttpStatusCode.OK, response.HttpStatus);
        await ExpectFailure("LimitExceeded", Request("😀x", "."), connection);
    }

    [Fact]
    public async Task AbsoluteLimitsAreInclusive()
    {
        var text = new string('a', 65_536);
        var pattern = new string('a', 1_024);
        var connection = Limit(65_536);
        using var response = await provider.InvokeOperation(Action, connection, Request(text, pattern));
        Assert.Equal(HttpStatusCode.OK, response.HttpStatus);
        await ExpectFailure("LimitExceeded", Request(text + "a", pattern), connection);
        await ExpectFailure("LimitExceeded", Request(text, pattern + "a"), connection);
    }

    [Fact]
    public async Task BadSyntaxAndUnknownActionsReturnSafeErrors()
    {
        await ExpectFailure("InvalidPattern", Request("private-text", "private-pattern["), Limit(100));
        await ExpectFailure("OperationNotSupported", Request("a", "a"), Limit(100), "private-operation");
    }

    [Fact]
    public async Task BacktrackingTimeoutDoesNotLeakDataOrReturnFalse()
    {
        var request = Request(new string('a', 128) + "private-text", @"\A(a+)+\z(?#private-pattern)");
        // InvokeOperation may execute synchronously. Keep the outer deadline independent of the matcher.
        await Task.Run(() => ExpectFailure("MatchTimeout", request, Limit(256)))
            .WaitAsync(TimeSpan.FromSeconds(10));
    }

    private async Task ExpectFailure(string code, TestRequest request,
        InsensitiveDictionary<JToken> connection, string operation = Action)
    {
        using var response = await provider.InvokeOperation(operation, connection, request);
        Assert.Equal(HttpStatusCode.BadRequest, response.HttpStatus);
        var body = Assert.IsType<JObject>(response.Body);
        Assert.Null(body["isMatch"]);
        Assert.Equal(code, body["error"]?.Value<string>("code"));
        Assert.False(string.IsNullOrWhiteSpace(body["error"]?.Value<string>("message")));
        Assert.DoesNotContain("private-", body.ToString());
    }

    private static InsensitiveDictionary<JToken> Limit(JToken maximum) =>
        new() { ["maxTextLength"] = maximum };

    private static TestRequest Request(string text, string pattern) => new()
    {
        Parameters = new InsensitiveDictionary<JToken> { ["text"] = text, ["pattern"] = pattern }
    };

    private sealed class TestRequest : ServiceOperationRequest
    {
        public override Task<ServiceProviderAuthenticationToken> GetAuthenticationToken(string authenticationIdentifier) =>
            throw new InvalidOperationException("Matching must not request credentials.");
    }

    private sealed class TestBuilder : IWebJobsBuilder
    {
        public IServiceCollection Services { get; } = new ServiceCollection();
    }
}
