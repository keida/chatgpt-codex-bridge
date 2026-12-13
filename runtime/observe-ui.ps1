$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$r=$env:BRIDGE_UI_INPUT|ConvertFrom-Json
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$ae=[System.Windows.Automation.AutomationElement]
$sc=[System.Windows.Automation.TreeScope]::Descendants
$o=[ordered]@{documentCount=0;codexMode=$false;previousReplyVisible=$false;newReplyPresent=$false;newReplyVisible=$false;blankEditor=$false;idleVoice=$false;activeOrSendButton=$false;projectLabelVisible=$false;sidebarChatVisible=$false}
$docs=@()
foreach($app in @(Get-Process -Name ChatGPT -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowHandle -ne 0})) {
 $root=$ae::FromHandle($app.MainWindowHandle)
 foreach($e in $root.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::NameProperty,[string]$r.chatName))) {
  if($e.Current.IsOffscreen){continue}
  $kind=[string]$e.Current.ControlType.ProgrammaticName
  if($kind -eq 'ControlType.Document'){$docs+=@($e)}
  if($kind -eq 'ControlType.ListItem'){$o.sidebarChatVisible=$true}
 }
 foreach($e in $root.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::NameProperty,[string]$r.projectName))){
  if(-not $e.Current.IsOffscreen){$o.projectLabelVisible=$true}
 }
 foreach($b in $root.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::ControlTypeProperty,[System.Windows.Automation.ControlType]::Button))){
  if(-not $b.Current.IsOffscreen -and $b.Current.Name -eq 'Switch mode, current mode: Codex'){$o.codexMode=$true}
 }
}
$o.documentCount=$docs.Count
if($docs.Count -eq 1){
 $doc=$docs[0]
 if($r.previousReply){
  $old=@($doc.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::NameProperty,[string]$r.previousReply)))
  $o.previousReplyVisible=(@($old|Where-Object{-not $_.Current.IsOffscreen}).Count -gt 0)
 }
 if($r.newReply){
  $new=@($doc.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::NameProperty,[string]$r.newReply)))
  $o.newReplyPresent=($new.Count -gt 0)
  $o.newReplyVisible=(@($new|Where-Object{-not $_.Current.IsOffscreen}).Count -gt 0)
 }
 $buttons=@($doc.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::ControlTypeProperty,[System.Windows.Automation.ControlType]::Button))|Where-Object{-not $_.Current.IsOffscreen})
 $o.idleVoice=(@($buttons|Where-Object{$_.Current.Name -eq 'Start voice chat'}).Count -eq 1)
 $o.activeOrSendButton=(@($buttons|Where-Object{$_.Current.Name -match '^(Send( message)?|Submit|Queue( message)?|Stop( generating)?|Steer)$'}).Count -gt 0)
 $eds=@($doc.FindAll($sc,[System.Windows.Automation.PropertyCondition]::new($ae::ControlTypeProperty,[System.Windows.Automation.ControlType]::Edit))|Where-Object{-not $_.Current.IsOffscreen -and $_.Current.IsEnabled})
 if($eds.Count -eq 1){
  try{
   $ed=$eds[0]
   $v=[string]$ed.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern).Current.Value
   $t=[string]$ed.GetCurrentPattern([System.Windows.Automation.TextPattern]::Pattern).DocumentRange.GetText(-1)
   $trim=[char[]]@(9,10,13,32,160,8203,65279)
   $v=$v.Trim($trim);$t=$t.Trim($trim);$n=([string]$ed.Current.Name).Trim($trim)
   $o.blankEditor=($v -eq $t -and ($v -eq '' -or $v -eq $n) -and $ed.Current.ClassName -match 'ProseMirror' -and $o.idleVoice -and -not $o.activeOrSendButton)
  }catch{}
 }
}
$o|ConvertTo-Json -Compress
