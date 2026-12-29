using LogicRegex.Extensions;
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Description;
using Microsoft.Azure.WebJobs.Host.Config;
using Microsoft.Azure.WebJobs.Hosting;
using Microsoft.Azure.Workflows.ServiceProviders.Abstractions;
using Microsoft.Extensions.DependencyInjection.Extensions;

[assembly: WebJobsStartup(typeof(LogicRegexStartup))]

namespace LogicRegex.Extensions;

public sealed class LogicRegexStartup : IWebJobsStartup
{
    public void Configure(IWebJobsBuilder builder)
    {
        builder.Services.TryAddSingleton<LogicRegexServiceOperationsProvider>();
        builder.AddExtension<LogicRegexExtension>();
    }
}

[Extension("LogicRegexServiceProvider", configurationSection: "LogicRegexServiceProvider")]
public sealed class LogicRegexExtension : IExtensionConfigProvider
{
    public LogicRegexExtension(ServiceOperationsProvider registry, LogicRegexServiceOperationsProvider provider)
    {
        registry.RegisterService(
            serviceName: LogicRegexServiceOperationsProvider.ServiceName,
            serviceOperationsProviderId: LogicRegexServiceOperationsProvider.ServiceId,
            serviceOperationsProviderInstance: provider);
    }

    // An action-only provider has no trigger bindings to initialise.
    public void Initialize(ExtensionConfigContext context) { }
}
