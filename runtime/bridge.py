"""Local, bounded Codex Desktop bridge. Transport, not authorization."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,queue,re,subprocess,threading,time,uuid
HOME=Path.home()
HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'evidence'
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ps(s,env=None):
 x=subprocess.run(['powershell.exe','-NoProfile','-Command',s],capture_output=True,timeout=20,check=True,env=env)
 return x.stdout.decode('utf-8-sig').strip()
def executable():
 identity=json.loads(ps("$i=[Security.Principal.WindowsIdentity]::GetCurrent();$p=[Security.Principal.WindowsPrincipal]::new($i);[pscustomobject]@{admin=$p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);session=(Get-Process -Id $PID).SessionId}|ConvertTo-Json -Compress"))
 need(not identity['admin'] and identity['session']>0,'NORMAL_INTERACTIVE_USER_REQUIRED')
 loc=ps("Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1 -ExpandProperty InstallLocation")
 exe=Path(loc)/'app/resources/codex.exe'
 need(exe.is_file(),'CODEX_EXECUTABLE_NOT_FOUND')
 return exe
def snapshot():
 return {str(HOME/k):sha(HOME/k) for k in ['.codex/AGENTS.md','.codex/config.toml','.codex/skills/boss-worker-control/SKILL.md','.codex/skills/boss-worker-control/references/packets.md','.agents/skills/d-ai/SKILL.md']}
def binding(p):
 b=load(p)
 for k in ('projectId','threadId'):
  need(str(uuid.UUID(b[k]))==b[k],'EXACT_UUID_REQUIRED:'+k)
 for k in ('projectName','chatName','cwd'):
  need(isinstance(b[k],str) and b[k].strip(),'BINDING_FIELD_REQUIRED:'+k)
 root=Path(b['cwd']);need(root.is_absolute() and root.is_dir(),'BOUND_ROOT_MISSING')
 b['cwd']=str(root.resolve(strict=True));return b
class RPC:
 def __init__(self,exe,b):
  self.p=subprocess.Popen([str(exe),'app-server','--listen','stdio://','-c','sandbox_mode="read-only"','-c','approval_policy="never"','-c','memories.use_memories=false','-c','memories.generate_memories=false'],cwd=b['cwd'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
  self.q=queue.Queue();self.seq=0
  def read():
   for line in self.p.stdout:
    try:self.q.put(json.loads(line))
    except (ValueError,UnicodeError):pass
   self.q.put(None)
  threading.Thread(target=read,daemon=True).start()
  try:
   self.rpc('initialize',{'clientInfo':{'name':'chatgpt_codex_bridge','version':'0.1.0'},'capabilities':{'experimentalApi':True}})
   self.send({'method':'initialized','params':{}})
  except Exception:self.close();raise
 def send(self,v):
  self.p.stdin.write((json.dumps(v,ensure_ascii=True)+'\n').encode());self.p.stdin.flush()
 def rpc(self,m,params):
  self.seq+=1;i=self.seq;self.send({'id':i,'method':m,'params':params})
  end=time.monotonic()+15
  while True:
   left=end-time.monotonic()
   if left<=0:raise TimeoutError(m)
   v=self.q.get(timeout=left)
   if v is None:raise RuntimeError('TRANSPORT_CLOSED')
   if v.get('id')==i and 'method' not in v:
    if 'error' in v:raise RuntimeError(m+' RPC_ERROR '+str(v['error'].get('code'))+' '+str(v['error'].get('message',''))[:180])
    return v.get('result',{})
 def close(self):
  if self.p.poll() is None:
   try:self.p.stdin.close()
   except Exception:pass
   try:self.p.wait(timeout=3)
   except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(timeout=6)
def matches(t,b):
 return t.get('id')==b['threadId'] and t.get('projectId')==b['projectId'] and t.get('name')==b['chatName'] and t.get('ephemeral') is False and Path(t.get('cwd','')).resolve()==Path(b['cwd'])
def read_state(a,b):
 p=a.rpc('project/read',{'projectId':b['projectId']})['project']
 need(p.get('id')==b['projectId'] and p.get('name')==b['projectName'],'PROJECT_IDENTITY_MISMATCH')
 need(len(p.get('roots',[]))==1 and Path(p['roots'][0]['path']).resolve()==Path(b['cwd']),'PROJECT_ROOT_MISMATCH')
 t=a.rpc('thread/read',{'threadId':b['threadId'],'includeTurns':True})['thread']
 need(matches(t,b),'THREAD_BINDING_MISMATCH')
 ls=a.rpc('thread/list',{'includedThreadIds':[b['threadId']],'cwd':b['cwd'],'currentAccountOnly':True,'archived':False,'limit':1,'useStateDbOnly':True})
 need(len(ls.get('data',[]))==1 and matches(ls['data'][0],b),'ACCOUNT_OR_INDEX_BINDING_MISMATCH')
 q=a.rpc('thread/queue/list',{'threadId':b['threadId'],'limit':100})
 need(q.get('nextCursor') is None,'QUEUE_PAGINATED_UNKNOWN')
 return t,q.get('data',[])
def last_reply(t):
 a=[i.get('text','') for i in t.get('items',[]) if i.get('type')=='agentMessage']
 return a[-1] if a else None
def summary(t,q,b):
 ts=t.get('turns',[]);last=ts[-1] if ts else {}
 return {'binding':b,'readerStatus':t.get('status'),'readerStatusIsNotLiveIdleProof':True,'turnCount':len(ts),'lastTurnId':last.get('id'),'lastTurnStatus':last.get('status'),'lastReply':last_reply(last),'queueCount':len(q)}
def observe(b,previous='',new=''):
 env=dict(os.environ,BRIDGE_UI_INPUT=json.dumps({'chatName':b['chatName'],'projectName':b['projectName'],'previousReply':previous,'newReply':new},ensure_ascii=True))
 return json.loads(ps((HERE/'observe-ui.ps1').read_text(encoding='utf-8-sig'),env))
def request(p,b):
 x=load(p);need(x.get('binding')==b,'REQUEST_BINDING_MISMATCH')
 need(str(uuid.UUID(x['requestId']))==x['requestId'],'REQUEST_UUID_REQUIRED')
 need(isinstance(x.get('taskId'),str) and x['taskId'].strip() and isinstance(x.get('revision'),int) and x['revision']>0,'TASK_REVISION_REQUIRED')
 need(isinstance(x.get('authorization'),str) and x['authorization'].strip() and x.get('noConflictOrStopConfirmed') is True,'CALLER_AUTHORITY_AND_OWNERSHIP_REQUIRED')
 need(isinstance(x.get('message'),str) and 0<len(x['message'])<=12000 and '\x00' not in x['message'],'MESSAGE_INVALID')
 need(isinstance(x.get('previousReply'),str) and x['previousReply'].strip() and isinstance(x.get('previousTurnId'),str) and x['previousTurnId'].strip(),'BASELINE_TURN_REQUIRED')
 if 'expectedReply' in x:need(isinstance(x['expectedReply'],str) and x['expectedReply'],'EXPECTED_REPLY_INVALID')
 return x
def prompt(x):return x['message']+'\n\nBridge request ID: '+x['requestId']
def item_matches(item,msg):
 return len(item)==1 and item[0].get('type')=='text' and item[0].get('text')==msg
def own_queued(q,x):return [v for v in q if item_matches(v.get('input',[]),prompt(x))]
def matched_turn(t,x):
 ts=t.get('turns',[]);idx=[i for i,z in enumerate(ts) if z['id']==x['previousTurnId']]
 need(len(idx)==1,'BASELINE_TURN_NOT_FOUND')
 later=ts[idx[0]+1:]
 if not later:return None
 matches=[z for z in later if any(i.get('type')=='userMessage' and item_matches(i.get('content',[]),prompt(x)) for i in z.get('items',[]))]
 need(len(later)==1 and len(matches)==1,'NEW_TURN_OWNERSHIP_AMBIGUOUS')
 return matches[0]
def write_receipt(path,r):
 temp=path.with_suffix('.tmp')
 temp.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(temp,path)
def read_result(t,q,b,x):
 turn=matched_turn(t,x);own=own_queued(q,x);reply=last_reply(turn) if turn else None
 return {'turnId':turn.get('id') if turn else None,'turnStatus':turn.get('status') if turn else None,'reply':reply,'queueCount':len(q),'ourQueuedIds':[v['id'] for v in own],'expectedReplyMatched':reply==x['expectedReply'] if 'expectedReply' in x else None}
def observation_status(result,expired):
 # A separate history reader can expose an unfinished persisted turn as interrupted.
 # Reconcile that same request by read-only polling. Never resume or resend it.
 if result['turnStatus']=='completed' and result['reply'] is not None and not result['ourQueuedIds']:
  return 'TURN_COMPLETED' if result['expectedReplyMatched'] is not False else 'HOLD_REPLY_MISMATCH'
 if not expired:return None
 if result['turnStatus'] in ('failed','interrupted','cancelled'):return 'HOLD_TURN_NOT_COMPLETED'
 return 'HOLD_PENDING_OR_UNVERIFIED'
def dispatch(exe,a,b,x,wait):
 path=EVIDENCE/(x['requestId']+'.json')
 r={'status':'RESERVED','binding':b,'requestId':x['requestId'],'taskId':x['taskId'],'revision':x['revision'],'promptSha256':hashlib.sha256(prompt(x).encode()).hexdigest(),'startedUtc':utc(),'submitted':False,'cleanup':'NOT_REQUESTED'}
 # Receipt reservation is deliberately irreversible: uncertainty requires reconciliation, not retry.
 try:
  with path.open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False)
 except FileExistsError:return {'status':'HOLD_RECEIPT_EXISTS','requestId':x['requestId'],'submitted':False,'receipt':str(path)}
 before=snapshot();requested=False
 try:
  t,q=read_state(a,b);s=summary(t,q,b)
  need(s['lastTurnId']==x['previousTurnId'] and s['lastTurnStatus']=='completed' and s['lastReply']==x['previousReply'] and not q,'BASELINE_OR_QUEUE_CHANGED')
  u=observe(b,x['previousReply'],x.get('expectedReply',''));r['uiBefore']=u
  need(u['documentCount']==1 and u['codexMode'] and u['previousReplyVisible'] and u['blankEditor'] and u['idleVoice'] and not u['activeOrSendButton'] and not u['newReplyPresent'],'VISIBLE_IDLE_CODEX_COMPOSER_NOT_VERIFIED')
  t,q=read_state(a,b);s=summary(t,q,b)
  need(s['lastTurnId']==x['previousTurnId'] and s['lastTurnStatus']=='completed' and s['lastReply']==x['previousReply'] and not q,'PRE_SEND_STATE_CHANGED')
  requested=True;r['submitted']=None;r['status']='QUEUE_REQUESTED';r['requestTimeUtc']=utc();write_receipt(path,r)
  cmd=[str(exe),'queue','-c','features.daemon_auto_start=false','--thread',b['threadId'],'--message',prompt(x)]
  p=subprocess.run(cmd,cwd=b['cwd'],capture_output=True,timeout=25)
  r['queueExit']=p.returncode;r['queueReceipt']=p.stdout.decode('utf-8-sig',errors='replace')[-1000:];r['queueError']=p.stderr.decode('utf-8-sig',errors='replace')[-1000:]
  m=re.search(r'Queued message ([0-9a-fA-F-]{36}) for thread '+re.escape(b['threadId']),r['queueReceipt'])
  need(p.returncode==0 and m,'QUEUE_ACCEPTANCE_UNCERTAIN')
  r['submitted']=True;r['queuedId']=m.group(1);r['status']='QUEUED';write_receipt(path,r)
  deadline=time.monotonic()+wait
  while True:
   t,q=read_state(a,b);result=read_result(t,q,b,x)
   r['result']=result
   observed={'turnId':result['turnId'],'turnStatus':result['turnStatus'],'queueCount':result['queueCount'],'replyPresent':result['reply'] is not None}
   states=r.setdefault('observedStates',[])
   if not states or states[-1]!=observed:
    states.append(observed);write_receipt(path,r)
   decision=observation_status(result,time.monotonic()>=deadline)
   if decision is not None:
    if decision in ('TURN_COMPLETED','HOLD_REPLY_MISMATCH'):
     r['uiAfter']=observe(b,x['previousReply'],result['reply'])
    r['status']=decision;break
   time.sleep(2)
 except Exception as e:r['status']='HOLD_NO_RETRY';r['error']=type(e).__name__+': '+str(e)
 finally:
  # Explicit test cleanup only; never cancel or interrupt running work.
  if requested and x.get('cancelOwnPendingOnHold') is True and r['status']!='TURN_COMPLETED':
   try:
    t,q=read_state(a,b);own=own_queued(q,x)
    if len(own)==1 and not matched_turn(t,x) and (not r.get('queuedId') or r['queuedId']==own[0]['id']):
     i=own[0]['id'];d=a.rpc('thread/queue/delete',{'threadId':b['threadId'],'queuedSubmissionId':i})
     _,q=read_state(a,b);r['cleanup']='OWN_PENDING_REMOVED' if d.get('deleted') and not any(v['id']==i for v in q) else 'UNVERIFIED'
    else:r['cleanup']='NO_UNAMBIGUOUS_PENDING_ITEM'
   except Exception as e:r['cleanup']='UNVERIFIED';r['cleanupError']=str(e)
  r['protectedUnchanged']=snapshot()==before
  if not r['protectedUnchanged']:r['status']='HOLD_PROTECTED_FILE_DRIFT'
  r['finishedUtc']=utc();r['receipt']=str(path);write_receipt(path,r)
 return r
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('action',choices=['inspect','open','dispatch','result'])
 ap.add_argument('--binding',required=True);ap.add_argument('--request');ap.add_argument('--wait',type=int,default=40)
 args=ap.parse_args();a=None
 try:
  b=binding(args.binding)
  if args.action in ('dispatch','result'):
   need(args.request,'REQUEST_FILE_REQUIRED');x=request(args.request,b)
  need(5<=args.wait<=120,'WAIT_OUT_OF_RANGE')
  if args.action=='dispatch' and (EVIDENCE/(x['requestId']+'.json')).exists():return {'status':'HOLD_RECEIPT_EXISTS','requestId':x['requestId'],'submitted':False}
  exe=executable();a=RPC(exe,b)
  if args.action=='dispatch':return dispatch(exe,a,b,x,args.wait)
  t,q=read_state(a,b);s=summary(t,q,b)
  if args.action=='result':return {'status':'RESULT_READ_ONLY',**read_result(t,q,b,x)}
  s['ui']=observe(b,s['lastReply'] or '')
  if args.action=='open':
   need(ps("Test-Path 'Registry::HKEY_CLASSES_ROOT\\codex'")=='True','CODEX_PROTOCOL_NOT_REGISTERED')
   os.startfile('codex://threads/'+b['threadId']);s['status']='OPEN_REQUESTED'
  else:s['status']='INSPECTED'
  return s
 except Exception as e:return {'status':'HOLD_NO_RETRY','error':type(e).__name__+': '+str(e),'submitted':None if args.action=='dispatch' else False,'note':'For dispatch uncertainty, inspect the original receipt and exact thread; never retry blindly.'}
 finally:
  if a:
   try:a.close()
   except Exception:pass
if __name__=='__main__':
 r=main();print(json.dumps(r,ensure_ascii=True))
