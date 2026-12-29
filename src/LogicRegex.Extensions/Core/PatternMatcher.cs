using System.Text.RegularExpressions;

namespace LogicRegex.Extensions.Core;

internal static class PatternMatcher
{
    public const int MaxTextLength = 65_536;
    public const int MaxPatternLength = 1_024;

    // Patterns come from trusted workflow configuration. Never build them from incoming text.
    public static bool IsMatch(string text, string pattern, bool caseSensitive)
    {
        var options = RegexOptions.CultureInvariant;
        if (!caseSensitive)
        {
            options |= RegexOptions.IgnoreCase;
        }

        return Regex.IsMatch(text, pattern, options, TimeSpan.FromMilliseconds(250));
    }
}
