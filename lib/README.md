# Published libraries

| Package | Role |
|---|---|
| [Reporting](../docs/Reporting.md) | Java publisher for actions, screenshots and comparisons. |
| Governance Kit g19 | Shared documentation and edition rules. |
| Core c6 | Lexical library consumed by the Governance Kit. |

JAR/POM pairs and the publisher source archive carry SHA-256 digests. The adapter checks that the Java process loaded the declared binary.

[Coordinates and digests](publications.json) · [Governance](../docs/governance/README.md)

## Reporting package adopted here

[JAR](atf-reporting-1.0.0-j34.jar) and [POM](atf-reporting-1.0.0-j34.pom) ship together. The [producer qualification](https://github.com/crististefanita/atf_j0/blob/main/release/reporting/1.0.0-j34/README.md) binds the pair to source and native tests.

The project build selects this version. See the [consumer verification](../artifacts/reporting-j34/README.md).
