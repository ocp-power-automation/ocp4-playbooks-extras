Node Feature Discovery (NFD) Operator Installation
=========
This playbook is used for Installation of NFD Operator and verificationof successful installation.


Requirements
------------

 - Running OCP 4.x or 5.x cluster is needed.
 - Cluster must support ImageDigestMirrorSet (OCP 4.13+).

Role Variables
--------------

| Variable                    | Required | Default                                    | Comments                                            |
|-----------------------------|----------|--------------------------------------------|-----------------------------------------------------|
| ocp_nfd  |yes | False| Flag to be set to true to run this playbook |
| nfd_cleanup  | no | False| Flag is used to clean NFD Operator resources |
| nfd_namespace | no | openshift-nfd | Target namespace for NFD Operator |
| update_channel  | no | It uses default channel | It is used to set subscription channel for NFD Operator |
| nfd_instance_image_version  | no | It uses cluster version(eg. 4.9) |This image is used while creating NFD Custom Resource |
| nfd_catalogsource  | no | It uses default redhat-operators CatalogSource | It is used to set Index-Image of NFD Operator in the CatalogSource |
| check_nxgzip_label  |no | False| set to true when using p10 or p11 server |

#### Note:

- To modify *ImageDigestMirrorSet*, update the template at `playbooks/roles/ocp-nfd-operator/templates/ImageDigestMirrorSet.yaml.j2`.

Default ImageDigestMirrorSet configuration:
```yaml
---
apiVersion: config.openshift.io/v1
kind: ImageDigestMirrorSet
metadata:
  name: nfd-images-mirror-set
spec:
  imageDigestMirrors:
  - mirrors:
    - registry.stage.redhat.io
    source: registry.redhat.io
```

Dependencies
------------

 - None

Example Playbook
----------------
```
---
- name: Include the Node Feature Discovery Operator role
  hosts: bastion
  roles:
  - ocp-nfd-operator
```

What's New
----------

- **Migrated from ImageContentSourcePolicy to ImageDigestMirrorSet** (OCP 4.13+ requirement)
- **Added registry.stage.redhat.io mirror to ImageDigestMirrorSet**
- **Added cleanup task (`cleanup.yml`)** to clean up NFD operator resources
- **Removed global-secret-update dependency**: No longer required

License
-------

See LICENCE.txt

Author Information
------------------

varad.ahirwadkar@ibm.com
Vaishnavi.Dukare@ibm.com
