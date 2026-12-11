# Launch the DG-14 search on the box so it survives the SSH session.
# Win32_Process.Create (not Start-Process) - per the Windows long-job discipline.
#
# Fresh log pair (search2.*): the first launch's log was written by a run that later hung on a
# spinning simulator; its records stay as the round's first (aborted) attempt, this one is the
# live attempt. The per-evaluation wall-clock bound (--cli-timeout) is what keeps a single
# pathological candidate from stalling a whole generation.
$cmd = 'cmd.exe /c "C:\Users\ghb\duck-rl\.venv\Scripts\python.exe C:\Users\ghb\dg14\dg14_es.py --mode search --base-dir C:\Users\ghb\dg14\base --cli C:\Users\ghb\duckbench\node_modules\duckbench\dist\main.js --seeds 32-63 --population 32 --generations 150 --sigma 0.05 --sigma-min 0.005 --sigma-max 0.09 --workers 1 --fitness best16 --cli-timeout 120 --out C:\Users\ghb\dg14\search2.jsonl > C:\Users\ghb\dg14\search2.log 2>&1"'
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd }
"pid=" + $r.ProcessId + " return=" + $r.ReturnValue
Start-Sleep -Seconds 25
Get-Content C:\Users\ghb\dg14\search2.log -Tail 4 -EA SilentlyContinue
