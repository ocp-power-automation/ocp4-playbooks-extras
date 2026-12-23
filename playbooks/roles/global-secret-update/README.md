Global Secret Update
=========

This is a role which creates a cluster-wide `ImageDigestMirrorSet` (`global-stage-mirror`) so that images pulled from `registry.redhat.io` by digest are redirected to `registry.stage.redhat.io`. This can be used in different ansible playbooks or separately.

### It performs following operations:  
- Render and apply the `global-stage-mirror` ImageDigestMirrorSet (`registry.redhat.io` -> `registry.stage.redhat.io`)
- If the IDMS was created or changed, wait for all MachineConfigPools to finish updating

Note:
-----
 - Only to run this role individually set `global_secret_update` to true.
 - To include this role in another playbook, please do not set `global_secret_update` to true. This role can be added directly.
 - The role does not modify the cluster pull secret.
 - An IDMS only redirects pulls made by digest. Pulls by tag are not redirected.

Requirements
------------

 - Running OCP 4.x cluster is needed.
 - The cluster pull secret (`secret/pull-secret` in `openshift-config`) must already contain credentials for `registry.stage.redhat.io`.

Role Variables
--------------

| Variable                    | Required | Default                                    | Comments                                            |
|-----------------------------|----------|--------------------------------------------|-----------------------------------------------------|
| global_secret_update| no | false  | Flag to be set to true to run this playbook  |


Dependencies
------------

 - None

Example Playbook
----------------
```
---
- name: Global Secret Update
  hosts: bastion
  roles:
    - role: global-secret-update
```

## License

See LICENCE.txt

## Author Information

varad.ahirwadkar@ibm.com
