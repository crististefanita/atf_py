package com.atf.governance.bridge;

import atf.governance.changes.TestChangeCli;
import com.fasterxml.jackson.databind.ObjectMapper;

/** Binds the hash-verified governance commands to the ATF-PY process. */
public final class TestChangeAudit {
    private TestChangeAudit() { }

    public static void main(String[] args) throws Exception {
        GovernancePublication.verify(TestChangeCli.class, new ObjectMapper());
        int status = TestChangeCli.run(args, System.out, System.err);
        if (status != 0) System.exit(status);
    }
}
