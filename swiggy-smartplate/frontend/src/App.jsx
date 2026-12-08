import React, { useCallback, useEffect, useState } from "react";
import {
  LayoutDashboard, Sparkles, IndianRupee, MapPin, Layers3,
  BriefcaseBusiness, Store, FileText, Menu, X, Sun, Moon,
  UtensilsCrossed, Star, Landmark, Trophy, Search, SlidersHorizontal,
  TrendingUp, Download
} from "lucide-react";
import {
  BarChart, Bar, PieChart, Pie, Cell, LineChart, Line, ScatterChart,
  Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from "recharts";
import { getJson, postJson, downloadUrl } from "./services/api";
import { KpiCard, PageHeader, EmptyState, DownloadButton } from "./components/Common";

const nav = [
  ["overview", "Overview", LayoutDashboard],
  ["finder", "Smart Restaurant Finder", Sparkles],
  ["value", "Value Analyzer", IndianRupee],
  ["locality", "Locality Intelligence", MapPin],
  ["cuisine", "Cuisine Gap Detector", Layers3],
  ["opportunities", "Business Opportunities", BriefcaseBusiness],
  ["explorer", "Restaurant Explorer", Store],
  ["reports", "Reports", FileText],
];
const COLORS = ["#fc8019", "#ffad42", "#38a169", "#3b82f6", "#8b5cf6", "#ec4899"];

function App() {
  const [active, setActive] = useState("overview");
  const [sidebar, setSidebar] = useState(false);
  const [dark, setDark] = useState(false);
  const [filters, setFilters] = useState({ locality: "", cuisine: "", min_rating: "", max_cost: "" });
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard(extra = filters) {
    setLoading(true);
    setError("");
    const params = new URLSearchParams();
    if (extra.locality) params.set("locality", extra.locality);
    if (extra.cuisine) params.set("cuisine", extra.cuisine);
    if (extra.min_rating) params.set("min_rating", extra.min_rating);
    if (extra.max_cost) params.set("max_cost", extra.max_cost);
    try { setDashboard(await getJson(`/api/dashboard${params.toString() ? `?${params}` : ""}`)); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  useEffect(() => { loadDashboard(); }, []);

  const content = () => {
    switch (active) {
      case "overview": return <Overview data={dashboard} loading={loading} filters={filters} setFilters={setFilters} apply={(extra) => loadDashboard(extra || filters)} />;
      case "finder": return <Finder />;
      case "value": return <ValueAnalyzer />;
      case "locality": return <LocalityPage />;
      case "cuisine": return <CuisinePage />;
      case "opportunities": return <OpportunityPage />;
      case "explorer": return <Explorer />;
      case "reports": return <Reports />;
      default: return null;
    }
  };

  return (
    <div className={dark ? "app dark" : "app"}>
      {sidebar && <div className="overlay" onClick={() => setSidebar(false)} />}
      <aside className={sidebar ? "sidebar open" : "sidebar"}>
        <div className="brand">
          <div className="brand-mark"><UtensilsCrossed size={22} /></div>
          <div><strong>SMARTPLATE</strong><span>Swiggy Market Intelligence</span></div>
          <button className="icon-button close" onClick={() => setSidebar(false)}><X size={20} /></button>
        </div>
        <nav>
          {nav.map(([id, label, Icon]) => (
            <button key={id} className={active === id ? "active" : ""} onClick={() => { setActive(id); setSidebar(false); }}>
              <Icon size={19} /><span>{label}</span>
            </button>
          ))}
        </nav>
        <div className="proxy-badge">
          <span className="live-dot" />
          <div><strong>Proxy dataset</strong><small>Synthetic demo sample</small></div>
        </div>
      </aside>
      <main>
        <div className="topbar">
          <button className="icon-button menu" onClick={() => setSidebar(true)}><Menu size={22} /></button>
          <div className="topbar-title">SWIGGY <span>SMARTPLATE</span></div>
          <button className="icon-button" onClick={() => setDark(!dark)}>{dark ? <Sun size={19} /> : <Moon size={19} />}</button>
        </div>
        {error && <div className="error-banner">{error}</div>}
        <div className="content">{content()}</div>
      </main>
    </div>
  );
}

function Overview({ data, loading, filters, setFilters, apply }) {
  if (loading) return <Loading />;
  if (!data) return null;
  const k = data.kpis;
  return <>
    <PageHeader eyebrow="MARKET OVERVIEW" title="Executive Dashboard"
      description="Restaurant market proxy dataset • analysis is independent of actual Swiggy performance"
      action={<DownloadButton href={downloadUrl(`/api/export/csv?${new URLSearchParams({
        ...(filters.locality ? {locality:filters.locality} : {}),
        ...(filters.cuisine ? {cuisine:filters.cuisine} : {}),
        ...(filters.min_rating ? {min_rating:filters.min_rating} : {}),
        ...(filters.max_cost ? {max_cost:filters.max_cost} : {}),
      }).toString()}`)} label="Export filtered data" />} />
    <div className="filter-bar">
      <input placeholder="Location" value={filters.locality} onChange={e => setFilters({...filters, locality: e.target.value})} />
      <input placeholder="Cuisine" value={filters.cuisine} onChange={e => setFilters({...filters, cuisine: e.target.value})} />
      <input type="number" min="0" max="5" step=".1" placeholder="Min rating" value={filters.min_rating} onChange={e => setFilters({...filters, min_rating: e.target.value})} />
      <input type="number" min="0" placeholder="Max cost" value={filters.max_cost} onChange={e => setFilters({...filters, max_cost: e.target.value})} />
      <button className="button primary" onClick={apply}><SlidersHorizontal size={17} />Apply</button>
      <button className="button ghost" onClick={() => {
        const reset = {locality:"", cuisine:"", min_rating:"", max_cost:""};
        setFilters(reset);
        apply(reset);
      }}>Reset</button>
    </div>
    <div className="kpi-grid">
      <KpiCard label="Restaurants analyzed" value={k.total.toLocaleString()} icon={Store} />
      <KpiCard label="Average rating" value={k.avg_rating} icon={Star} tone="green" />
      <KpiCard label="Avg. cost for two" value={`₹${k.avg_cost.toLocaleString()}`} icon={IndianRupee} tone="blue" />
      <KpiCard label="Cuisine categories" value={k.cuisine_count} icon={UtensilsCrossed} tone="purple" />
      <KpiCard label="Top locality" value={k.top_locality} icon={MapPin} tone="pink" />
      <KpiCard label="Best value" value={k.best_value} icon={Trophy} tone="gold" />
    </div>
    <div className="chart-grid">
      <ChartCard title="Restaurant distribution" subtitle="Top localities">
        <ResponsiveContainer width="100%" height={280}><BarChart data={data.localities} layout="vertical" margin={{left:20}}>
          <CartesianGrid strokeDasharray="3 3" /><XAxis type="number" /><YAxis dataKey="name" type="category" width={110} tick={{fontSize:11}} />
          <Tooltip /><Bar dataKey="count" fill="#fc8019" radius={[0,6,6,0]} />
        </BarChart></ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Cuisine distribution" subtitle="Leading categories">
        <ResponsiveContainer width="100%" height={280}><PieChart><Pie data={data.cuisines} dataKey="count" nameKey="name" cx="50%" cy="50%" outerRadius={95} label>
          {data.cuisines.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
        </Pie><Tooltip /></PieChart></ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Rating distribution" subtitle="Listings by rating range">
        <ResponsiveContainer width="100%" height={260}><BarChart data={data.rating_distribution}>
          <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="range" tick={{fontSize:10}} /><YAxis /><Tooltip />
          <Bar dataKey="count" fill="#38a169" radius={[5,5,0,0]} />
        </BarChart></ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Affordability analysis" subtitle="Price category comparison">
        <ResponsiveContainer width="100%" height={260}><BarChart data={data.price_categories}>
          <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" /><YAxis /><Tooltip />
          <Bar dataKey="count" fill="#3b82f6" radius={[5,5,0,0]} />
        </BarChart></ResponsiveContainer>
      </ChartCard>
    </div>
  </>;
}

function Finder() {
  const [form, setForm] = useState({ locality:"", cuisine:"", min_rating:"", max_budget:"800", vegetarian:"" });
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [requestError,setRequestError]=useState("");
  const [metadata,setMetadata]=useState(null);
  useEffect(() => {
    getJson("/api/metadata").then(setMetadata).catch((error) => setRequestError(error.message));
  }, []);
  async function run(e) {
    e.preventDefault(); setLoading(true); setRequestError("");
    try {
      setResults(await postJson("/api/recommendations", {
        locality: form.locality || null, cuisine: form.cuisine || null,
        min_rating: Number(form.min_rating || 0), max_budget: Number(form.max_budget || 800),
        vegetarian: form.vegetarian || null,
      }));
    } catch (error) {
      setRequestError(error.message || "Unable to reach the analytics API.");
    } finally { setLoading(false); }
  }
  return <>
    <PageHeader eyebrow="AI-ASSISTED DISCOVERY" title="Smart Restaurant Finder" description="Ranked using a transparent, dataset-based scoring model" />
    <div className="split-layout">
      <form className="panel form-panel" onSubmit={run}>
        <h3>Find my best match</h3>
        <label>Preferred locality<input list="supported-localities" value={form.locality} onChange={e=>setForm({...form,locality:e.target.value})} placeholder="Enter any place" /><datalist id="supported-localities">{(metadata?.localities || []).map(place=><option key={place} value={place}/>)}</datalist></label>
        <label>Cuisine preference<input value={form.cuisine} onChange={e=>setForm({...form,cuisine:e.target.value})} placeholder="e.g. Biryani" /></label>
        <label>Minimum rating<input type="number" min="0" max="5" step=".1" value={form.min_rating} onChange={e=>setForm({...form,min_rating:e.target.value})} /></label>
        <label>Maximum budget (for two)<input type="number" min="100" value={form.max_budget} onChange={e=>setForm({...form,max_budget:e.target.value})} /></label>
        <label>Vegetarian preference<select value={form.vegetarian} onChange={e=>setForm({...form,vegetarian:e.target.value})}><option value="">No preference</option><option value="Yes">Vegetarian-supported listing</option></select></label>
        <button className="button primary wide" disabled={loading}><Sparkles size={17} />{loading ? "Ranking..." : "Find restaurants"}</button>
        <div className="formula">Score = 40% rating + 30% affordability + 20% cuisine match + 10% locality match. {metadata?.coverage_note}</div>
      </form>
      <div className="panel results-panel">
        <h3>Recommended listings</h3>
        {requestError ? <EmptyState text={requestError} /> :
          !results ? <EmptyState text="Set preferences and find the strongest matches." /> :
          results.items.length ? <div className="restaurant-list">{results.items.map((r,i)=><RestaurantCard key={r.id} item={r} rank={i+1} />)}</div> : <EmptyState text={results.message || "No restaurants match these preferences. Try a higher budget or broader filters."} />}
      </div>
    </div>
  </>;
}

function RestaurantCard({ item, rank }) {
  return <article className="restaurant-card">
    <div className="rank">{rank}</div>
    <div className="restaurant-info">
      <h4>{item.name}</h4>
      <p><MapPin size={14}/>{item.locality} <span>•</span> {item.cuisines}</p>
      <p className="explanation">{item.recommendation_explanation || `Value score ${item.value_score || "-"}`}</p>
    </div>
    <div className="metrics">
      <span className="rating"><Star size={14}/>{item.rating || "N/A"}</span>
      <strong>₹{item.approx_cost_for_two}</strong>
      <small>{item.recommendation_score ? `Match ${item.recommendation_score}` : `Value ${item.value_score}`}</small>
    </div>
  </article>;
}

function ValueAnalyzer() {
  const {data,loading,error,retry}=useAnalytics("/api/value-analysis");
  if(loading) return <Loading />;
  if(error) return <FetchError error={error} retry={retry}/>;
  return <>
    <PageHeader eyebrow="PRICING INTELLIGENCE" title="Value-for-Money Analyzer" description="Score = 55% normalized rating + 45% affordability versus the dataset median cost" />
    <div className="chart-grid wide-cards">
      <ChartCard title="Rating vs. approximate cost" subtitle="Each point is a listing">
        <ResponsiveContainer width="100%" height={330}><ScatterChart margin={{left:10,bottom:20}}><CartesianGrid/><XAxis type="number" dataKey="approx_cost_for_two" name="Cost"/><YAxis type="number" dataKey="rating" name="Rating" domain={[0,5]}/><Tooltip cursor={{strokeDasharray:"3 3"}}/><Scatter data={data.scatter} fill="#fc8019"/></ScatterChart></ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Price category comparison" subtitle="Rating and listing availability">
        <ResponsiveContainer width="100%" height={330}><BarChart data={data.price_comparison}><CartesianGrid strokeDasharray="3 3"/><XAxis dataKey="name"/><YAxis/><Tooltip/><Legend/><Bar dataKey="avg_rating" fill="#38a169" name="Avg rating"/></BarChart></ResponsiveContainer>
      </ChartCard>
    </div>
    <div className="three-column">
      <ListPanel title="Best value ranking" items={data.ranked}/>
      <ListPanel title="Affordable high-rated" items={data.affordable}/>
      <ListPanel title="Expensive low-rated" items={data.expensive}/>
    </div>
  </>;
}

function LocalityPage() {
  const {data,loading,error,retry}=useAnalytics("/api/locality-analysis");
  if(loading) return <Loading />;
  if(error) return <FetchError error={error} retry={retry}/>;
  return <>
    <PageHeader eyebrow="LOCATION INTELLIGENCE" title="Locality Intelligence" description="Supply, pricing, ratings and affordable choice across listed localities" />
    <ChartCard title="Restaurant availability" subtitle="Listings by locality">
      <ResponsiveContainer width="100%" height={340}><BarChart data={data.items} layout="vertical" margin={{left:25}}><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="locality" width={120} tick={{fontSize:11}}/><Tooltip/><Bar dataKey="restaurant_count" fill="#fc8019" radius={[0,6,6,0]}/></BarChart></ResponsiveContainer>
    </ChartCard>
    <DataTable columns={[
      ["Locality","locality"],["Restaurants","restaurant_count"],["Avg rating","avg_rating"],["Avg cost","avg_cost"],["Affordable listings","affordable_count"]
    ]} rows={data.items}/>
  </>;
}

function CuisinePage() {
  const {data,loading,error,retry}=useAnalytics("/api/cuisine-analysis");
  if(loading) return <Loading />;
  if(error) return <FetchError error={error} retry={retry}/>;
  return <>
    <PageHeader eyebrow="SUPPLY GAP ANALYSIS" title="Cuisine Gap Detector" description={data.caveat}/>
    <div className="chart-grid">
      <ChartCard title="Most represented" subtitle="Listing representation in proxy data">
        <ResponsiveContainer width="100%" height={300}><BarChart data={data.common} layout="vertical" margin={{left:15}}><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="name" width={95} tick={{fontSize:10}}/><Tooltip/><Bar dataKey="count" fill="#fc8019"/></BarChart></ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Least represented" subtitle="Supply signal; not demand evidence">
        <ResponsiveContainer width="100%" height={300}><BarChart data={data.least} layout="vertical" margin={{left:15}}><CartesianGrid strokeDasharray="3 3"/><XAxis type="number"/><YAxis type="category" dataKey="name" width={95} tick={{fontSize:10}}/><Tooltip/><Bar dataKey="count" fill="#8b5cf6"/></BarChart></ResponsiveContainer>
      </ChartCard>
    </div>
    <DataTable columns={[["Cuisine","name"],["Listings","count"],["Avg rating","avg_rating"],["Avg cost","avg_cost"]]} rows={data.items.sort((a,b)=>b.count-a.count)}/>
  </>;
}

function OpportunityPage() {
  const {data,loading,error,retry}=useAnalytics("/api/business-opportunities");
  if(loading) return <Loading />;
  if(error) return <FetchError error={error} retry={retry}/>;
  return <>
    <PageHeader eyebrow="ONBOARDING PRIORITIES" title="Business Opportunities" description="Evidence-based listing opportunity signals" />
    <div className="insight-banner"><TrendingUp size={20}/><div><strong>Scoring method</strong><p>{data.method}</p></div></div>
    <div className="opportunity-grid">{data.items.map((item,i)=><article className="opportunity-card" key={item.locality}>
      <div className="opportunity-head"><div><span>Priority {i+1}</span><h3>{item.locality}</h3></div><strong>{item.opportunity_score}</strong></div>
      <div className="opportunity-facts"><span>{item.restaurant_count} listings</span><span>{item.affordable_count} affordable</span><span>{item.avg_rating} avg rating</span></div>
      <p>{item.explanation}</p>
    </article>)}</div>
  </>;
}

function Explorer() {
  const [params,setParams]=useState({search:"",locality:"",cuisine:"",sort:"rating",order:"desc",page:1});
  const [data,setData]=useState(null);
  const [selected,setSelected]=useState([]);
  const [comparison,setComparison]=useState(null);
  const [detail,setDetail]=useState(null);
  const [loadError,setLoadError]=useState("");
  async function load(p=params){const q=new URLSearchParams({...p}); try {setData(await getJson(`/api/restaurants?${q}`)); setLoadError("");} catch(error) {setLoadError(error.message);}}
  useEffect(()=>{load()},[]);
  async function compare(){if(selected.length<2)return;setComparison(await postJson("/api/compare",{ids:selected}));}
  return <>
    <PageHeader eyebrow="RESTAURANT DIRECTORY" title="Restaurant Explorer" description="Search, filter, sort and compare listings" />
    <div className="filter-bar explorer-filter">
      <div className="search-box"><Search size={17}/><input placeholder="Search restaurant name" value={params.search} onChange={e=>setParams({...params,search:e.target.value})}/></div>
      <input placeholder="Locality" value={params.locality} onChange={e=>setParams({...params,locality:e.target.value})}/>
      <input placeholder="Cuisine" value={params.cuisine} onChange={e=>setParams({...params,cuisine:e.target.value})}/>
      <select value={params.sort} onChange={e=>setParams({...params,sort:e.target.value})}><option value="rating">Rating</option><option value="approx_cost_for_two">Cost</option><option value="name">Name</option></select>
      <select value={params.order} onChange={e=>setParams({...params,order:e.target.value})}><option value="desc">Descending</option><option value="asc">Ascending</option></select>
      <button className="button primary" onClick={()=>load({...params,page:1})}>Search</button>
      <button className="button secondary" disabled={selected.length<2} onClick={compare}>Compare {selected.length ? `(${selected.length})` : ""}</button>
    </div>
    {loadError && <FetchError error={loadError} retry={()=>load(params)}/>}
    {data && (data.items.length ? <div className="explorer-grid">{data.items.map(r=><article className="explorer-card" key={r.id}>
      <label className="select-check"><input type="checkbox" checked={selected.includes(r.id)} onChange={()=>setSelected(selected.includes(r.id)?selected.filter(id=>id!==r.id):[...selected,r.id].slice(-5))}/><span>Select</span></label>
      <h3>{r.name}</h3><p><MapPin size={14}/>{r.locality}</p><p>{r.cuisines}</p>
      <div className="explorer-metrics"><span><Star size={14}/>{r.rating || "N/A"}</span><strong>₹{r.approx_cost_for_two}</strong><small>Value {r.value_score}</small></div>
      <button className="detail-button" onClick={()=>setDetail(r)}>View details</button>
    </article>)}</div>:<EmptyState />)}
    {data && <div className="pagination"><button disabled={params.page<=1} onClick={()=>{const p={...params,page:params.page-1};setParams(p);load(p)}}>Previous</button><span>{params.page} / {data.pages}</span><button disabled={params.page>=data.pages} onClick={()=>{const p={...params,page:params.page+1};setParams(p);load(p)}}>Next</button></div>}
    {comparison && <div className="panel comparison"><h3>Restaurant comparison</h3><DataTable columns={[["Name","name"],["Locality","locality"],["Rating","rating"],["Cost","approx_cost_for_two"],["Value","value_score"]]} rows={comparison.items}/></div>}
    {detail && <div className="modal-backdrop" onClick={()=>setDetail(null)}><div className="detail-modal" role="dialog" aria-modal="true" aria-label="Restaurant details" onClick={e=>e.stopPropagation()}>
      <button className="modal-close" onClick={()=>setDetail(null)} aria-label="Close details"><X size={18}/></button>
      <span className="eyebrow">RESTAURANT DETAILS</span>
      <h3>{detail.name}</h3>
      <p><MapPin size={15}/> {detail.locality}</p>
      <p>{detail.cuisines}</p>
      <div className="detail-grid"><span><b>{detail.rating || "N/A"}</b>Rating</span><span><b>₹{detail.approx_cost_for_two}</b>Cost for two</span><span><b>{detail.value_score}</b>Value score</span><span><b>{detail.online_order}</b>Online order</span></div>
    </div></div>}
  </>;
}

function Reports() {
  return <>
    <PageHeader eyebrow="EXPORT CENTER" title="Reports" description="Download data and analysis outputs for further review" />
    <div className="report-grid">
      <article className="report-card"><div className="report-icon"><Download size={22}/></div><h3>Filtered restaurant CSV</h3><p>Export the current proxy dataset with all normalized restaurant fields.</p><DownloadButton href={downloadUrl("/api/export/csv")} label="Download CSV" /></article>
      <article className="report-card"><div className="report-icon"><FileText size={22}/></div><h3>Analysis PDF</h3><p>Download a concise report with top value listings and dataset provenance.</p><DownloadButton href={downloadUrl("/api/export/pdf")} label="Download PDF" /></article>
      <article className="report-card"><div className="report-icon"><BriefcaseBusiness size={22}/></div><h3>Business opportunity report</h3><p>Review locality opportunity scores and their contributing factors.</p><button className="button primary" onClick={()=>window.open(downloadUrl("/api/export/opportunities/pdf"),"_blank")}>Open opportunity report</button></article>
    </div>
  </>;
}

function ChartCard({title,subtitle,children}) {
  return <section className="panel chart-card"><div className="panel-heading"><div><h3>{title}</h3><span>{subtitle}</span></div></div>{children}</section>;
}

function ListPanel({title,items}) {
  return <section className="panel list-panel"><h3>{title}</h3>{items.length ? items.slice(0,8).map((r,i)=><div className="mini-row" key={r.id}><span>{i+1}</span><div><strong>{r.name}</strong><small>{r.locality}</small></div><b>{r.value_score}</b></div>):<EmptyState/>}</section>;
}

function DataTable({columns,rows}) {
  return <div className="panel table-panel"><div className="table-scroll"><table><thead><tr>{columns.map(([label])=><th key={label}>{label}</th>)}</tr></thead><tbody>{rows.map((row,i)=><tr key={i}>{columns.map(([label,key])=><td key={key}>{typeof row[key]==="number"?row[key].toLocaleString():row[key]}</td>)}</tr>)}</tbody></table></div></div>;
}

function Loading() { return <div className="loading"><div className="spinner"/><span>Loading analytics...</span></div>; }

function useAnalytics(path) {
  const [state,setState]=useState({data:null,loading:true,error:""});
  const load=useCallback(async()=>{
    setState({data:null,loading:true,error:""});
    try { setState({data:await getJson(path),loading:false,error:""}); }
    catch(error) { setState({data:null,loading:false,error:error.message || "Unable to load analytics."}); }
  },[path]);
  useEffect(()=>{load();},[load]);
  return {...state,retry:load};
}

function FetchError({error,retry}) {
  return <section className="panel fetch-error" role="alert"><strong>Could not load this dashboard.</strong><p>{error}</p><button className="button primary" onClick={retry}>Retry</button></section>;
}

export default App;
