# Drive agy (Gemini) through draw -> render -> look rounds without giving it shell access.
# usage: powershell -File gen/agy_rounds.ps1 -Rounds 4
param([int]$Rounds = 4, [string]$Model = 'gemini-4-neon-high', [string]$Brief = 'characters/knife-girl/GEMINI_V2.md', [string]$Log = 'discussion/_knife-gemini-v2.log')
Set-Location G:/111/pixel-character-lab
$settings = 'C:/Users/SKYLIGHT/AppData/Local/Temp/claude/s/877745851059/scratchpad/agy-settings.json'
$py = '.venv/Scripts/python.exe'
$log = $Log
"" | Set-Content $log
function Check {
    $a = & $py -X utf8 characters/knife-girl/preview.py gemini 2>&1 | Out-String
    $b = & $py -X utf8 gen/clean_check.py characters/knife-girl/gemini/out/standing.png characters/knife-girl/gemini/underlay.png characters/knife-girl/gemini/out/check.png 2>&1 | Out-String
    return ($a + $b).Trim()
}
$first = "Work in G:/111/pixel-character-lab. Read $Brief and do turn 1 of it (look at refs/knife-girl/ref.jpg and your current characters/knife-girl/gemini/out/preview.png first). Do not run any command; the harness renders after your turn. Edit only files in characters/knife-girl/gemini/."
"=== round 1" | Add-Content $log
& agy -p $first --model $Model --mode accept-edits --settings $settings *>> $log
for ($r = 2; $r -le $Rounds; $r++) {
    $res = Check
    "=== check before round $r`n$res" | Add-Content $log
    $msg = "Round $r. The harness ran your build.py. Results:`n$res`nOpen and look at characters/knife-girl/gemini/out/preview.png and characters/knife-girl/gemini/out/check.png (and the underlay and ref again if useful). Say in two lines what is still wrong, then fix it in build.py. If the build failed, fix the error. Do not run any command."
    & agy -c -p $msg --model $Model --mode accept-edits --settings $settings *>> $log
}
$res = Check
"=== final check`n$res" | Add-Content $log
"ALL DONE" | Add-Content $log
