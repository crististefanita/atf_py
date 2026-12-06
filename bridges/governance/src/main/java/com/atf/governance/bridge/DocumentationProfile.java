package com.atf.governance.bridge;

import atf.governance.documentation.profiled.DiagramSupportRules;
import atf.governance.documentation.profiled.TechnologyOverviewRules;
import atf.governance.markdown.MarkdownChecks;
import atf.governance.markdown.MarkdownChecks.Check;
import atf.governance.markdown.MarkdownSource;
import atf.governance.markdown.MermaidGraph;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

/** Adapts the shared Markdown rules to the Python project's documentation. */
final class DocumentationProfile {
    private static final String COMPACT_FLOW = "%%{init: {\"theme\":\"neutral\",\"themeVariables\":{\"fontSize\":\"15px\"},\"flowchart\":{\"curve\":\"linear\",\"nodeSpacing\":24,\"rankSpacing\":20,\"padding\":8}}}%%";
    private static final Pattern COMMAND = Pattern.compile("^\\s*(?:(?:PS\\s+[^>]*>|\\$|>)\\s*)?(?:&\\s*)?(?:uv|python|pytest|mvn)(?:\\.cmd)?(?:\\s|$)");
    private static final Pattern URL_TARGET = Pattern.compile("\\[([^\\]]+)\\]\\([^\\n)]+\\)");
    private static final Pattern PRESENTATION = Pattern.compile("(?i)<(?:style|font|div)\\b|<[^>]*\\bstyle\\s*=");
    private static final DiagramSupportRules.FlowProfile FLOW = new DiagramSupportRules.FlowProfile(
            Set.of("flowchart", "graph"), Set.of("LR"), 3, 2, 3, true);
    private static final DiagramSupportRules.SupportProfile SUPPORT = new DiagramSupportRules.SupportProfile(
            Pattern.compile("(?i)^Legend(?:ă)?\\b"), Pattern.compile("(?i)^(?:References|Referințe)\\b"),
            2, 5, 200, true, true);

    private DocumentationProfile() { }

    static List<Check> inspect(Path root, String relative, MarkdownSource source) {
        var findings = new ArrayList<Check>();
        if (relative.equals("docs/testing/README.md")) {
            findings.addAll(TechnologyOverviewRules.routes(source, List.of(
                    new TechnologyOverviewRules.Route("ATF_TestingStrategy.md", null, "DOC-TESTING-STRATEGY",
                            "The testing inventory has no visible link to the strategy",
                            "Link to ATF_TestingStrategy.md from the testing inventory."))));
        }
        findings.addAll(MarkdownChecks.typedFences(source));
        findings.addAll(MarkdownChecks.disclosures(source));
        findings.addAll(MarkdownChecks.tables(source));
        findings.addAll(MarkdownChecks.presentation(source, PRESENTATION));
        findings.addAll(MarkdownChecks.collapsedCommands(source, COMMAND,
                Set.of("python", "py", "mermaid", "json", "yaml", "toml", "html", "xml")));
        findings.addAll(DiagramSupportRules.inspect(source, FLOW, SUPPORT));
        var lines = source.lines().stream().map(line -> new MarkdownSource.Line(line.number(),
                line.text().stripLeading().startsWith(">") ? "" : URL_TARGET.matcher(line.text()).replaceAll("$1"),
                line.depth())).toList();
        MarkdownChecks.prose(new MarkdownSource(lines, List.of(), List.of(), List.of()), 224)
                .forEach(check -> findings.add(new Check(check.code(), check.line(), check.observed(),
                        "Keep one decision per paragraph. Use a table for comparisons, a list for steps, and a horizontal diagram for flow.")));
        for (var table : source.tables()) {
            int width = table.rows().getFirst().size();
            if (width > 4 || width < 2)
                findings.add(new Check("DOC-TABLE", table.start(), "Table is outside the 2–4 column budget",
                        "Group related facts or move operational detail to its own guide."));
        }
        var first = true;
        for (var block : source.blocks()) {
            if (!block.language().equals("mermaid")) continue;
            var graph = MermaidGraph.parse(block.body());
            if (!Set.of("flowchart", "graph").contains(graph.type())) continue;
            if (!block.body().lines().findFirst().orElse("").strip().equals(COMPACT_FLOW))
                findings.add(new Check("DOC-DIAGRAM-STYLE", block.start(), "Diagram lacks the compact profile",
                        "Copy the opening Mermaid initialization from the architecture guide."));
            if (graph.nodes().size() > 8 || first && relative.equals("README.md") && overwide(graph))
                findings.add(new Check("DOC-DIAGRAM-OVERVIEW", block.start(), "The diagram exceeds its overview budget",
                        "Use one question, at most six concepts and five stages on the first screen. Put secondary detail in the legend."));
            first = false;
        }
        return List.copyOf(findings);
    }

    private static boolean overwide(MermaidGraph graph) {
        if (graph.nodes().size() > 6) return true;
        var destinations = graph.nodes();
        for (int step = 0; step < 5; step++) {
            var previous = destinations;
            destinations = graph.edges().stream().filter(edge -> previous.contains(edge.from()))
                    .map(MermaidGraph.Edge::to).collect(java.util.stream.Collectors.toUnmodifiableSet());
            if (destinations.isEmpty()) return false;
        }
        return true;
    }
}
