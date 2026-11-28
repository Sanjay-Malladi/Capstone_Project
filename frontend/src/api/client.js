const API=import.meta.env.VITE_API_URL||"http://127.0.0.1:8000/api";
const KEY="cloud225_token";
export const readToken=()=>sessionStorage.getItem(KEY);
export const saveToken=t=>sessionStorage.setItem(KEY,t);
export const clearToken=()=>{sessionStorage.removeItem(KEY);localStorage.removeItem(KEY);};
export async function api(path,options={}){const headers={"Content-Type":"application/json",...(options.headers||{})};if(readToken())headers.Authorization=`Bearer ${readToken()}`;const r=await fetch(`${API}${path}`,{...options,headers});const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(typeof d.detail==="string"?d.detail:Array.isArray(d.detail)?d.detail.map(x=>x.msg).join(", "):"Request failed. Please try again.");return d;}
export async function downloadFile(path,filename,options={}){const headers={...(options.headers||{})};if(readToken())headers.Authorization=`Bearer ${readToken()}`;const r=await fetch(`${API}${path}`,{...options,headers});if(!r.ok){const d=await r.json().catch(()=>({}));throw new Error(d.detail||"Download failed.");}const blob=await r.blob();const href=URL.createObjectURL(blob);const a=document.createElement("a");a.href=href;a.download=filename;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(href);}
