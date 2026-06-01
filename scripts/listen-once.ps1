# One-shot speech-to-text using Windows Speech API (no PyAudio needed)
param(
    [int]$TimeoutSeconds = 10
)

Add-Type -AssemblyName System.Speech
$engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine
$engine.SetInputToDefaultAudioDevice()
$grammar = New-Object System.Speech.Recognition.DictationGrammar
$engine.LoadGrammar($grammar)
[Console]::Error.WriteLine("Listening...")
$result = $engine.Recognize([TimeSpan]::FromSeconds($TimeoutSeconds))
if ($result -and $result.Text) {
    Write-Output $result.Text
}
