package com.atf.governance.bridge;

import atf.governance.changes.TestChangeCli;
import com.fasterxml.jackson.databind.ObjectMapper;

/** Delegates the project CLI to the hash-verified Governance Kit. */
public final class TestChangeAudit {
    private TestChangeAudit() { }

    public static void main(String[] args) throws Exception {
        GovernancePublication.verify(TestChangeCli.class, new ObjectMapper());
        TestChangeCli.main(args);
    }
}
