OCP - Network Observability Operator (backend tests)
=========

The `ocp-network-observability` role runs the Network Observability backend e2e tests (Ginkgo suite from `https://github.com/netobserv/netobserv-operator`, `integration-tests/backend`). The Ginkgo suite installs the Network Observability operator (and the resources it needs) itself, including the ImageDigestMirrorSet, so the role does not apply an IDMS, ICSP or CatalogSource. The role only does the following:

1. Selects the catalog image for the release type (`catalog-ystream` or `catalog-zstream`) from the `noo_release_type` role var.
2. Installs Go (ppc64le), clones `netobserv/netobserv-operator` and installs the `ginkgo` CLI (`go install`).
3. Sets the environment needed by the e2e run (`PATH`, `KUBECONFIG`, `MULTISTAGE_PARAM_OVERRIDE_NETOBSERV_CS_IMAGE`, `GOOS=linux`, `GOARCH=ppc64le`) with the Ansible `environment` keyword and exports `QE_KUBEADMIN_PASSWORD` from the kubeadmin password file for the Ginkgo run.
4. Builds the test binary (`make build-test-binary`) and runs `ginkgo run e2e-tests.test`.

Test results
------------

Failed tests do not fail the playbook. The playbook ends successfully once Ginkgo has run, and the results are read from the files in `noo_directory` (default `/tmp/network-observability`):

| File                                         | Content                                                                                      |
|----------------------------------------------|----------------------------------------------------------------------------------------------|
| `noo-backend-e2e-result-<date>.txt`          | Complete Ginkgo output.                                                                      |
| `noo-backend-e2e-summary-<date>.txt`         | Ginkgo exit code, the `Ran N of M Specs` line, the `Passed / Failed / Pending / Skipped` count line and the failed tests. If N is lower than M, the suite stopped early (for example a suite timeout) and the remaining specs are counted as skipped but did not run. |
| `noo-backend-e2e-status-log-<date>.txt`      | Release type, catalog image, OCP version and the installed Network Observability operator CSV version. |

The status log is informational and never fails the playbook. The Ginkgo suite installs and cleans up its resources itself, so the CSV can be missing after the run. Copies of the CSV that OLM creates in every namespace are not listed. Errors in the setup steps (Go install, clone, build) still fail the playbook.

Requirements
------------

- Stable OCP 4.x ppc64le cluster. Only a few tests that use a LokiStack need object storage (for example S3).
- Run on the bastion with access to the cluster `kubeconfig` and `kubeadmin-password` files.

Role Variables
--------------

| Variable                    | Required | Default                                              | Comments                                                                                                                       |
|-----------------------------|----------|------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|
| noo_role_enable             | No       | false                                                | Enables the role execution.                                                                                                    |
| noo_backend_e2e             | No       | true                                                 | Enables the backend e2e run for Network Observability.                                                                         |
| noo_directory               | No       | /tmp/network-observability                           | Working directory path.                                                                                                        |
| noo_release_type            | Yes, unless `noo_catalogsource_image` is set | empty string                     | `ystream` for y-stream releases (2.1, 2.2 ...) or `zstream` for z-stream releases (2.0.1, 2.0.2 ...). It selects `catalog-ystream` or `catalog-zstream`. |
| noo_catalogsource_image     | No       | empty string                                         | Catalog image passed to the tests. Overrides the release type default. If empty, `quay.io/redhat-user-workloads/ocp-network-observab-tenant/catalog-<release type>:latest` is used. |
| noo_operator_repo           | No       | https://github.com/netobserv/netobserv-operator.git  | Repository containing the backend tests.                                                                                       |
| noo_operator_branch         | No       | main                                                 | Branch of the repository to test.                                                                                              |
| noo_go_tarball              | No       | https://go.dev/dl/go1.23.2.linux-ppc64le.tar.gz      | Golang tarball URL for ppc64le/linux.                                                                                          |
| noo_kubeconfig              | No       | /root/openstack-upi/auth/kubeconfig                  | Path of the cluster kubeconfig, exported as `KUBECONFIG`.                                                                      |
| noo_kubeadmin_password_file | No       | /root/openstack-upi/auth/kubeadmin-password          | File with the kubeadmin password, exported as `QE_KUBEADMIN_PASSWORD`.                                                         |

The e2e environment (`PATH`, `KUBECONFIG`, `MULTISTAGE_PARAM_OVERRIDE_NETOBSERV_CS_IMAGE`, `GOOS`, `GOARCH`) is set by the role through the Ansible `environment` keyword (`vars/main.yml`). It is not read from the shell environment, user inputs are the role vars above.

Example Playbook
----------------

```
- name:
  hosts: bastion
  roles:
  - ocp-network-observability
```

Steps to run the playbook
--------------------------

Common steps:

- Set `noo_role_enable: true` in `examples/all.yaml` OR `examples/ocp_network_observability_vars.yaml`, or pass `-e noo_role_enable=true`. `noo_backend_e2e` is already `true` by default.

- Change the `examples/inventory` if the bastion is not the local host.

- Set the release type for the build with `-e noo_release_type=ystream` (or `zstream`), unless `noo_catalogsource_image` is set.

- The backend tests need a recent Go (`go.mod` of `netobserv-operator` sets the minimum). Set `noo_go_tarball` to a matching ppc64le tarball, e.g. `-e noo_go_tarball=https://go.dev/dl/go1.26.3.linux-ppc64le.tar.gz`.

Option 1 - run only this role (recommended):

```
ansible-playbook -i examples/inventory -e @examples/ocp_network_observability_vars.yaml -e noo_role_enable=true -e noo_release_type=ystream playbooks/ocp-network-observability.yml
```

Option 2 - run through `main.yml`:

```
ansible-playbook -i examples/inventory -e @examples/all.yaml playbooks/main.yml
```

`main.yml` imports the playbooks of all roles, so Ansible loads every one of them even when only `noo_role_enable` is `true`. Any problem in another role (for example a missing collection such as `community.general`, which provides the `make` module used by `ocp-e2e`, or a wrong playbook file name in `main.yml`) stops the run before this role starts. If that happens, use Option 1.


License
-------

BSD


Author Information
------------------

Pradnya.Repal@ibm.com
