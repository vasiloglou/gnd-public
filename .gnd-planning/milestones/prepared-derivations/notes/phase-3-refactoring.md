# C3 refactoring review

Keep the graph traversal with the snapshot, using derivation_dependencies for all clauses. SCC completion follows from the transitive walk. Existing strata still control execution order. The optional heads parameter gives the ordinary path the same selection boundary as exact and recursive execution. Full calls omit it. Keep base multiplicity and filter by relation identity only.

Source opaque detection now has one implementation shared with full dispatch. The prepared base alone cannot see claimed opaque rows. The checker and snapshot continue to use different projections because checker observation does not expose the new reasons. No changes to the separate session, evidence or imported compatibility identities are required.
