"""First targeted assertion and local witness in the unchanged P procedure."""
def target(label):
    for prefix,line,name in (
        ('container_',236,'actual'),('override_',260,'data'),('cap_',269,'data'),
        ('untagged_',323,'calls'),('native_legacy_',523,'tokens')):
        if label.startswith(prefix):
            return line,name
    return dict(adjacency_append=(276,'data'),legacy_alias_reverse=(301,'tokens'),
        sort_fault=(342,'seen'),sort_visibility=(355,'seen'),exact_list=(370,'expected'),
        trusted_bypass=(443,'before'),trusted_growth=(463,'rows'),
        forced_fallback=(478,'expected'),association_storage=(560,'rows'))[label]
