using System.Globalization;
using System.Text;
using LogicRegex.Extensions.Core;
using Microsoft.Azure.Workflows.ServiceProviders.Abstractions;
using Microsoft.WindowsAzure.ResourceStack.Common.Collections;
using Microsoft.WindowsAzure.ResourceStack.Common.Swagger.Entities;

namespace LogicRegex.Extensions;

public sealed partial class LogicRegexServiceOperationsProvider
{
    private const uint Purple = 0x7042C4;
    private const string Glyph = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
          <rect width="32" height="32" rx="5" fill="#7042C4"/>
          <circle cx="8" cy="23" r="2.5" fill="white"/>
          <path d="M20 6v14M14 9.5l12 7M14 16.5l12-7" stroke="white" stroke-width="2.6"/>
        </svg>
        """;
    private static readonly Uri Icon = new("data:image/svg+xml;base64," +
        Convert.ToBase64String(Encoding.UTF8.GetBytes(Glyph)));

    public ServiceOperationApi GetService() => new()
    {
        Id = ServiceId,
        Name = ServiceName,
        Type = DesignerApiType.ServiceProvider,
        Properties = new ServiceOperationApiProperties
        {
            DisplayName = "LogicRegex",
            Description = "Match text using regular expressions in the workflow host.",
            Capabilities = [ApiCapability.Actions],
            BrandColor = Purple,
            IconUri = Icon,
            ConnectionParameters = new ConnectionParameters
            {
                AdditionalParameters = new InsensitiveDictionary<ConnectionStringParameters>
                {
                    [LimitKey] = new()
                    {
                        Type = ConnectionStringType.IntegerType,
                        UIDefinition = new UIDefinition
                        {
                            DisplayName = "Maximum text length",
                            Description = "Limit each input to 1–65536 UTF-16 code units.",
                            Tooltip = "No credentials required. Use 65536 for the full limit.",
                            Constraints = new Constraints
                            {
                                Required = "true",
                                Default = PatternMatcher.MaxTextLength.ToString(CultureInfo.InvariantCulture)
                            }
                        }
                    }
                }
            }
        }
    };

    public IEnumerable<ServiceOperation> GetOperations(bool expandManifest)
    {
        var service = GetService();
        var match = new ServiceOperation
        {
            Name = MatchOperation,
            Id = MatchOperation,
            Type = MatchOperation,
            Properties = new ServiceOperationProperties
            {
                Api = service.GetFlattenedApi(),
                Summary = "Match regular expression",
                Description = "Check whether text matches a configured .NET regular expression.",
                OperationType = OperationType.ServiceProvider,
                Visibility = Visibility.Important,
                BrandColor = Purple,
                IconUri = Icon
            }
        };
        return new[] { expandManifest ? match.CloneWithManifest(MatchManifest(service)) : match };
    }

    private static ServiceOperationManifest MatchManifest(ServiceOperationApi service) => new()
    {
        Connector = service,
        ConnectionReference = new ConnectionReferenceFormat
        {
            ReferenceKeyFormat = ConnectionReferenceKeyFormat.ServiceProvider
        },
        InputsLocation = [InputsLocation.Inputs, InputsLocation.Parameters],
        Settings = new OperationManifestSettings
        {
            SecureData = new OperationManifestSettingWithOptions<SecureDataOptions>(),
            TrackedProperties = new OperationManifestSetting { Scopes = [OperationScope.Action] }
        },
        Inputs = new SwaggerSchema
        {
            Type = SwaggerSchemaType.Object,
            Required = ["text", "pattern"],
            Properties = new OrdinalDictionary<SwaggerSchema>
            {
                ["text"] = new() { Type = SwaggerSchemaType.String, Title = "Text", Description = "For example, a filename." },
                ["pattern"] = new()
                {
                    Type = SwaggerSchemaType.String, Title = "Regular expression", MinLength = 1,
                    MaxLength = PatternMatcher.MaxPatternLength,
                    Description = "Use a trusted pattern from your workflow configuration."
                },
                ["caseSensitive"] = new()
                {
                    Type = SwaggerSchemaType.Boolean, Title = "Case sensitive",
                    Description = "Defaults to true. Set false to ignore case using invariant culture."
                }
            }
        },
        Outputs = new SwaggerSchema
        {
            Type = SwaggerSchemaType.Object,
            Properties = new OrdinalDictionary<SwaggerSchema>
            {
                ["body"] = new()
                {
                    Type = SwaggerSchemaType.Object,
                    Required = ["isMatch"],
                    Properties = new OrdinalDictionary<SwaggerSchema>
                    {
                        ["isMatch"] = new()
                        {
                            Type = SwaggerSchemaType.Boolean, Title = "Is match",
                            Description = "False is a successful non-match."
                        }
                    }
                }
            }
        }
    };
}
