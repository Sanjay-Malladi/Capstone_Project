import {useCallback,useEffect,useState} from "react";
import {Activity} from "lucide-react";
import {api,clearToken,readToken,saveToken,downloadFile} from "./api/client";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import Alert from "./components/Alert";
import LoginPage from "./pages/LoginPage";
import HomePage from "./pages/HomePage";
import AnalyzePage from "./pages/AnalyzePage";
import ComparePage from "./pages/ComparePage";
import HistoryPage from "./pages/HistoryPage";
import ProfilePage from "./pages/ProfilePage";
import ObjectivesPage from "./pages/ObjectivesPage";
import SettingsPage from "./pages/SettingsPage";

export default function App(){
 const [user,setUser]=useState(null),[authChecked,setAuthChecked]=useState(false),[page,setPage]=useState("home"),[authMode,setAuthMode]=useState("login"),[authForm,setAuthForm]=useState({name:"",email:"",password:""}),[repoUrl,setRepoUrl]=useState(""),[compareUrls,setCompareUrls]=useState(["",""]),[result,setResult]=useState(null),[comparison,setComparison]=useState(null),[history,setHistory]=useState([]),[profileName,setProfileName]=useState(""),[loading,setLoading]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState(""),[mobileOpen,setMobileOpen]=useState(false);
 useEffect(()=>{let cancelled=false;async function restore(){if(!readToken()){setAuthChecked(true);return;}try{const u=await api("/auth/me");if(!cancelled){setUser(u);setProfileName(u.name||"");}}catch{clearToken();}finally{if(!cancelled)setAuthChecked(true);}}restore();return()=>{cancelled=true;};},[]);
 const refreshHistory=useCallback(async()=>{try{const rows=await api("/history");setHistory(Array.isArray(rows)?rows:[]);}catch(e){setError(e.message);}},[]);
 useEffect(()=>{if(user)refreshHistory();},[user,refreshHistory]);
 function navigate(p){setPage(p);setError("");setNotice("");setMobileOpen(false);if(p==="history")refreshHistory();}
 async function submitAuth(e){e.preventDefault();setLoading(true);setError("");try{const d=await api(authMode==="login"?"/auth/login":"/auth/register",{method:"POST",body:JSON.stringify(authForm)});saveToken(d.access_token);setUser(d.user);setProfileName(d.user.name||"");setPage("home");setAuthForm({name:"",email:"",password:""});}catch(e){setError(e.message);}finally{setLoading(false);}}
 async function analyze(e){e.preventDefault();setLoading(true);setError("");setNotice("");setResult(null);try{const d=await api("/repositories/analyze",{method:"POST",body:JSON.stringify({repository_url:repoUrl.trim()})});setResult(d);setNotice("Repository analysis completed and saved.");await refreshHistory();}catch(e){setError(e.message);}finally{setLoading(false);}}
 async function compare(e){e.preventDefault();setLoading(true);setError("");setNotice("");setComparison(null);try{const d=await api("/repositories/compare",{method:"POST",body:JSON.stringify({repositories:compareUrls.map(x=>x.trim())})});setComparison(d);setNotice("Repository comparison completed.");await refreshHistory();}catch(e){setError(e.message);}finally{setLoading(false);}}
 async function downloadComparison(){try{const ids=(comparison?.results||[]).map(x=>x.id).filter(Boolean);if(ids.length<2)throw new Error("Run a comparison first.");await downloadFile("/repositories/compare/export","InfraScope_Comparison.xlsx",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({analysis_ids:ids})});}catch(e){setError(e.message);}}
 async function openHistory(item){try{setLoading(true);const d=await api(`/history/${item.id}`);setResult(d);setRepoUrl(d.repo_url);setPage("analyze");setError("");setNotice("Opened saved analysis. The displayed evidence is from its saved record.");}catch(e){setError(e.message);}finally{setLoading(false);}}
 async function exportHistory(item){try{await downloadFile(`/repositories/${item.id}/export`,`${(item.repo_full_name||"repository").replace("/","_")}_infrascope.xlsx`);}catch(e){setError(e.message);}}
 async function saveProfile(e){e.preventDefault();setLoading(true);setError("");try{const d=await api("/auth/profile",{method:"PATCH",body:JSON.stringify({name:profileName.trim()})});setUser(d);setProfileName(d.name||"");setNotice("Profile updated successfully.");}catch(e){setError(e.message);}finally{setLoading(false);}}
 async function deleteHistory(id){if(!window.confirm("Delete this repository analysis from your history?"))return;try{await api(`/history/${id}`,{method:"DELETE"});setHistory(rows=>rows.filter(x=>x.id!==id));setNotice("Analysis removed from history.");}catch(e){setError(e.message);}}
 function logout(){clearToken();setUser(null);setHistory([]);setResult(null);setComparison(null);setPage("home");setError("");setNotice("");setAuthMode("login");}
 if(!authChecked)return <div className="loading-screen"><div className="brand-mark"><Activity size={24}/></div><strong>InfraScope</strong><span>Loading your workspace…</span></div>;
 if(!user)return <LoginPage mode={authMode} setMode={m=>{setAuthMode(m);setError("");}} form={authForm} setForm={setAuthForm} onSubmit={submitAuth} loading={loading} error={error}/>;
 return <div className="app-shell"><Sidebar page={page} navigate={navigate} historyCount={history.length} mobileOpen={mobileOpen} setMobileOpen={setMobileOpen}/><main className="main-area"><Topbar user={user} page={page} navigate={navigate} setMobileOpen={setMobileOpen} logout={logout}/><div className="page-content"><Alert type="error" message={error} onDismiss={()=>setError("")}/><Alert type="success" message={notice} onDismiss={()=>setNotice("")}/>
 {page==="home"&&<HomePage user={user} history={history} navigate={navigate}/>}
 {page==="analyze"&&<AnalyzePage repoUrl={repoUrl} setRepoUrl={setRepoUrl} onSubmit={analyze} loading={loading} result={result}/>}
 {page==="compare"&&<ComparePage urls={compareUrls} setUrls={setCompareUrls} onSubmit={compare} loading={loading} comparison={comparison} onExport={downloadComparison}/>}
 {page==="history"&&<HistoryPage items={history} onDelete={deleteHistory} onAnalyze={()=>navigate("analyze")} onOpen={openHistory} onExport={exportHistory}/>}
 {page==="profile"&&<ProfilePage user={user} name={profileName} setName={setProfileName} onSubmit={saveProfile} loading={loading}/>}
 {page==="settings"&&<SettingsPage/>}
 {page==="objectives"&&<ObjectivesPage/>}
 </div><footer className="footer"><span>InfraScope · Open-Source Infrastructure Assessment</span><span>Evidence-based repository analysis · CLOUD-225 CP1</span></footer></main></div>;
}
