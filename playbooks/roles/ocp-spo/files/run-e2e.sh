re_run_count=0
max_re_runs=1
SPO_WORKDIR="/tmp/openshift_test_private_e2e"

echo -e "\ne2e summary:" > $SPO_WORKDIR/e2e-summary.txt
cat "${SPO_WORKDIR}/multi-filter-tests-logs.txt" | tail -n 1 >> $SPO_WORKDIR/e2e-summary.txt
sed -e 's/\"/\\"/g;s/.*/\"&\"/' "${SPO_WORKDIR}/multi-filter-tests-logs.txt" | awk '/Failing tests:/,EOF' | tail -n +3 | head -n -2 > $SPO_WORKDIR/failed_tests.txt
while [ $re_run_count -lt $max_re_runs ] && [ "0" -ne "$(wc -l < "${SPO_WORKDIR}/failed_tests.txt")" ]
do
    re_run_count=$(( $re_run_count + 1 ))
    ./bin/extended-platform-tests run -f $SPO_WORKDIR/failed_tests.txt -o $SPO_WORKDIR/e2e-re-run-output-${re_run_count}.txt
    sed -e 's/\"/\\"/g;s/.*/\"&\"/' "${SPO_WORKDIR}/e2e-re-run-output-${re_run_count}.txt" | awk '/Failing tests:/,EOF' | tail -n +3 | head -n -2 > $SPO_WORKDIR/failed_tests.txt
done
if [  $re_run_count -ne 0 ]; then
  echo -e "\n\ne2e summary after re-running:" >> $SPO_WORKDIR/e2e-summary.txt
  cat $SPO_WORKDIR/failed_tests.txt >> $SPO_WORKDIR/e2e-summary.txt
  cat "${SPO_WORKDIR}/e2e-re-run-output-${re_run_count}.txt" | tail -n 2 >> $SPO_WORKDIR/e2e-summary.txt
fi
