# Speaks every phrase with the voices already installed in Windows, at normal and lowered pitch.
# Output: data/raw/voice-synth/<voice>_<phrase id>.wav
$root = Resolve-Path "$PSScriptRoot\..\.."
$out = "$root\data\raw\voice-synth"
$phrases = Get-Content "$PSScriptRoot\phrases.json" -Raw -Encoding UTF8 | ConvertFrom-Json
function Get-Ssml($text, $lang, $pitch) {
    "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='$lang'><prosody pitch='$pitch'>$text</prosody></speak>"
}
$pitches = @{ "" = "+0%"; "low" = "-35%" }

Add-Type -AssemblyName System.Speech
$sapi = New-Object System.Speech.Synthesis.SpeechSynthesizer
$sapi.SelectVoice("Microsoft Zira Desktop")
$format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($p in $phrases) { foreach ($k in $pitches.Keys) {
    $sapi.SetOutputToWaveFile("$out\american$($k)_$($p.id).wav", $format)
    $sapi.SpeakSsml((Get-Ssml $p.text "en-US" $pitches[$k]))
} }
$sapi.SetOutputToNull()

Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
[void][Windows.Media.SpeechSynthesis.SpeechSynthesisStream, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
$helia = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.DisplayName -like "*Helia*" } | Select-Object -First 1
$one = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$one.Voice = $helia
foreach ($p in $phrases) { foreach ($k in $pitches.Keys) {
    $task = $asTask.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream]).Invoke($null, @($one.SynthesizeSsmlToStreamAsync((Get-Ssml $p.text "pt-PT" $pitches[$k]))))
    $task.Wait()
    $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($task.Result)
    $file = [System.IO.File]::Create("$out\portuguese$($k)_$($p.id).wav")
    $stream.CopyTo($file); $file.Close()
} }
"$((Get-ChildItem $out -Filter *.wav).Count) files written"
