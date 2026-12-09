package com.atf.governance.bridge;

import atf.governance.ProjectScope;
import atf.governance.packages.PackageCohesionRules;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** Projects native source files and indexed documentation into the published membership rule. */
final class DirectoryCohesion {
    private static final int LIMIT = 8;

    private DirectoryCohesion() { }

    static List<MarkdownLinkAudit.Finding> inspect(Path root, List<String> sources, List<String> documents)
            throws IOException {
        var sourceGroups = new TreeMap<String, Set<String>>();
        for (Path file : ProjectScope.required(root, sources).files()) {
            add(sourceGroups, root.relativize(file.getParent()), file.getFileName().toString());
        }

        var documentGroups = new TreeMap<String, Set<String>>();
        for (String document : documents) {
            if (!document.startsWith("docs/")) continue;
            Path file = Path.of(document);
            Path group = file.getParent();
            add(documentGroups, group, file.getFileName().toString());
            while (group.getParent() != null) {
                add(documentGroups, group.getParent(), group.getFileName() + "/");
                group = group.getParent();
            }
        }
        var findings = new ArrayList<MarkdownLinkAudit.Finding>();
        check(sourceGroups, "GOV-COHESION", findings);
        check(documentGroups, "DOC-DIRECTORY-SIZE", findings);
        documentGroups.forEach((group, members) -> {
            if (!members.contains("README.md")) findings.add(new MarkdownLinkAudit.Finding("DOC-DIRECTORY-INDEX",
                    group + "/README.md", "The documentation group has no index", "Add the owner index"));
        });
        return findings;
    }

    private static void add(Map<String, Set<String>> groups, Path group, String member) {
        groups.computeIfAbsent(group.toString().replace('\\', '/'), ignored -> new TreeSet<>()).add(member);
    }

    private static void check(Map<String, Set<String>> groups, String rule, List<MarkdownLinkAudit.Finding> findings) {
        PackageCohesionRules.check(groups, LIMIT, Map.of()).forEach(finding ->
                findings.add(new MarkdownLinkAudit.Finding(rule, finding.scope(),
                        finding.files().size() + " immediate entries: " + finding.files(),
                        "Keep at most " + LIMIT + " entries by splitting responsibilities")));
    }
}
