import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
export const loadComplaints = createAsyncThunk('complaints/load', async () => (await fetch(`${API}/complaints`)).json());
export const createComplaint = createAsyncThunk('complaints/create', async (body) => (await fetch(`${API}/complaints`, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) })).json());
export const analyzeComplaint = createAsyncThunk('complaints/analyze', async (id) => ({ id, analysis: await (await fetch(`${API}/complaints/${id}/analyze`, {method:'POST'})).json() }));
const slice = createSlice({ name:'complaints', initialState:{items:[], selected:null, loading:false}, reducers:{select:(s,a)=>{s.selected=a.payload}}, extraReducers:(b)=>b
 .addCase(loadComplaints.fulfilled,(s,a)=>{s.items=a.payload;s.selected=s.selected ?? a.payload[0]?.id})
 .addCase(createComplaint.fulfilled,(s,a)=>{s.items.unshift(a.payload);s.selected=a.payload.id})
 .addCase(analyzeComplaint.fulfilled,(s,a)=>{const x=s.items.find(i=>i.id===a.payload.id);if(x) Object.assign(x,{...a.payload.analysis,ai_summary:a.payload.analysis.summary,ai_reasoning:a.payload.analysis.reasoning,status:'Under Triage'})}) });
export const {select}=slice.actions; export default slice.reducer;
