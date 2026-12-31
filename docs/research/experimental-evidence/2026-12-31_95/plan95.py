"""S1.95. One first-hit assertion per fixture. File, line, local and optional counter."""
SELECTOR, OBS, MUT, LEGACY = ["tests/structural_organization/test_f2i3a_selector_extraction.py","tests/structural_organization/test_f2k5b_occurrence_observation.py","tests/structural_organization/test_f2k5c_mutation_and_exclusion.py","tests/structural_organization/test_f2k1_traversal_boundary.py"]


def target(label):
    variant='tests/structural_organization/test_f2k5d_comparative_feasibility.py'
    if label.startswith('admission_fault_'):
        return SELECTOR,190,'after',None
    if label.startswith('selector_'):
        return SELECTOR,148,'trace',None
    if label.startswith('depth_'):
        return 'tests/structural_organization/test_f2i1_shared_walk_admission.py',219,'examined',None
    if label=='legacy_plain':
        return variant,520,'baseline',None
    if label.startswith('replay_'):
        return variant,872,'actual',None
    if not label.startswith('control_'):
        raise ValueError(label)
    label=label[8:]
    if label.startswith('admission_'):
        return SELECTOR,287,'counters','queries_attempted'
    if label.startswith('consumer_'):
        return OBS,564,'expected',None
    if label.startswith('context_'):
        return OBS,600,'context','adjacency_queries_attempted'
    if label.startswith('p5_one_shot'):
        return OBS,530,'counts','queries_succeeded'
    if label.startswith('p5_') and label.endswith(('_duplicate','_missing')):
        return OBS,502,'counts','queries_failed'
    if label.startswith('p7_') and label.endswith(('_bypass','_perturbed')):
        return OBS,636,'original',None
    if label.startswith(('p5_','p7_')):
        return OBS,329,'result',None
    if label.startswith('p8_retrieval'):
        return MUT,340,'counts','native_adjacency_lookups'
    if label.startswith('p8_effect'):
        return MUT,365,'state','examined'
    if label=='p8_final_reference':
        return MUT,393,'reached',None
    if label.startswith('p8_final_'):
        return MUT,433,'counts','parity_verified_queries'
    if label=='p8_publication':
        return MUT,464,'reached',None
    if label.startswith('exclusion_C'):
        return MUT,520,'old','examined'
    if label=='exclusion_D':
        return MUT,561,'tree',None
    if label=='legacy_pickle':
        return LEGACY,245,'restored',None
    raise ValueError(label)

