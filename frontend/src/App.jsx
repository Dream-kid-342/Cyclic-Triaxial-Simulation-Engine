import React, { useEffect, useState, useRef, useMemo } from 'react';
import {
    Play, Download, Settings, BarChart3, Droplets, Activity, Maximize2, Home, Save,
    Upload, Camera, Database, FileJson, RotateCcw, Layout, Layers, Box, Globe
} from 'lucide-react';
import ReactECharts from 'echarts-for-react';
import * as echarts from 'echarts';
import 'echarts-gl';

function App() {
    const [view, setView] = useState('dashboard'); // 'dashboard', 'visualizer', 'settings'
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [running, setRunning] = useState(false);
    const [autoRotate, setAutoRotate] = useState(true);
    const [isProcessing, setIsProcessing] = useState(false);
    const [processStep, setProcessStep] = useState("");
    const [plotTimestamp, setPlotTimestamp] = useState(Date.now());



    const [particles, setParticles] = useState([]);
    const [config3d, setConfig3d] = useState({
        height: 1.0, radius: 0.35, num_particles: 140, particle_radius: 0.03,
        colors: { start: '#4575b4', end: '#d73027' }
    });

    const [configSim, setConfigSim] = useState(null);
    const [fetchingParticles, setFetchingParticles] = useState(false);
    const chartRef = useRef(null);

    useEffect(() => { init(); }, []);

    const init = async () => {
        setLoading(true);
        // Load config first to know what to fetch
        await fetchConfigSim();
        await Promise.all([fetchData(), fetchConfig3d()]);
        setLoading(false);
    };

    const fetchData = async () => {
        try {
            const res = await fetch('/api/data');
            const json = await res.json();
            if (json.success) setData(json);
            else setError(json.error);
        } catch (err) { setError("Connection failed"); }
    };

    const fetchConfig3d = async () => {
        try {
            const res = await fetch('/api/config-3d');
            const json = await res.json();
            if (json.success) {
                setConfig3d(json.config);
                fetchParticles(json.config);
            }
        } catch (err) { }
    };

    const fetchConfigSim = async () => {
        try {
            const res = await fetch('/api/config-sim');
            const json = await res.json();
            if (json.success) setConfigSim(json.config);
        } catch (err) { }
    };

    const fetchParticles = async (cfg = config3d) => {
        setFetchingParticles(true);
        try {
            const query = new URLSearchParams({
                height: cfg.height, radius: cfg.radius,
                num_particles: cfg.num_particles, particle_radius: cfg.particle_radius
            }).toString();
            const res = await fetch(`/api/particles?${query}`);
            const json = await res.json();
            if (json.success && json.particles) {
                setParticles(json.particles);
            }
        } catch (err) { } finally { setFetchingParticles(false); }
    };

    const saveConfig3d = async () => {
        try {
            const res = await fetch('/api/config-3d', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(config3d)
            });
            if ((await res.json()).success) alert("3D Config Saved Successfully");
        } catch (err) { }
    };

    const saveConfigSim = async () => {
        try {
            setIsProcessing(true);
            setProcessStep("Applying Configuration Changes...");
            const res = await fetch('/api/config-sim', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(configSim)
            });
            const data = await res.json();
            if (data.success) {
                setProcessStep("Config Applied. Running Simulation Batch Pipeline...");
                const runRes = await fetch('/run', { method: 'POST' });
                const runData = await runRes.json();
                if (runData.success) {
                    setProcessStep("Finalizing Results...");
                    setPlotTimestamp(Date.now());
                    await Promise.all([fetchData(), fetchParticles()]);
                } else {

                    alert("Simulation Error: " + runData.error);
                }
            } else {
                alert("Config Error: " + data.error);
            }
        } catch (err) {
            alert("Network error during processing");
        } finally {
            setIsProcessing(false);
            setProcessStep("");
        }
    };


    const resetToOriginal = async () => {
        if (!confirm("Restore all systems to original baseline template?")) return;
        try {
            const res = await fetch('/api/config-sim', { method: 'DELETE' });
            if ((await res.json()).success) {
                await init();
                alert("Baseline Restored Successfully");
            }
        } catch (err) { }
    };

    const runSimulation = async () => {
        try {
            setRunning(true);
            const res = await fetch('/run', { method: 'POST' });
            const json = await res.json();
            if (json.success) await Promise.all([fetchData(), fetchParticles()]);
            else alert("Error: " + json.error);
        } catch (err) { alert("Network error"); } finally { setRunning(false); }
    };

    const launchPFC3D = async () => {
        try {
            const res = await fetch('/api/run-pfc3d', { method: 'POST' });
            const json = await res.json();
            if (json.success) alert(json.message);
            else alert("Error: " + json.error);
        } catch (err) { alert("Network error"); }
    };

    // --- ECharts-GL Components ---
    const ThreeDScene = ({ particles, config3d }) => {
        const option = useMemo(() => {
            const colorStart = config3d.colors.start;
            const colorEnd = config3d.colors.end;

            // Map particles to [x, z, y, height_val] for coloring
            const data = particles.map(p => {
                const h = p[2] / (config3d.height || 1.0);
                return [p[0], p[2], p[1], h];
            });

            return {
                backgroundColor: 'transparent',
                visualMap: {
                    show: false,
                    min: 0,
                    max: 1,
                    inRange: {
                        color: [colorStart, colorEnd]
                    }
                },
                xAxis3D: { type: 'value', name: 'X', min: -config3d.radius, max: config3d.radius },
                yAxis3D: { type: 'value', name: 'Z', min: 0, max: config3d.height },
                zAxis3D: { type: 'value', name: 'Y', min: -config3d.radius, max: config3d.radius },
                grid3D: {
                    boxWidth: 100 * (config3d.radius * 2),
                    boxHeight: 100 * config3d.height,
                    boxDepth: 100 * (config3d.radius * 2),
                    viewControl: {
                        autoRotate: autoRotate,
                        autoRotateSpeed: 10,
                        beta: 40,
                        alpha: 20,
                        distance: 200
                    },
                    postEffect: {
                        enable: true,
                        bloom: { enable: true, intensity: 0.1 }
                    },
                    light: {
                        main: { intensity: 1.2, shadow: true },
                        ambient: { intensity: 0.3 }
                    }
                },
                series: [{
                    type: 'scatter3D',
                    data: data,
                    symbolSize: 12,
                    shading: 'lambert',
                    itemStyle: { opacity: 1 },
                    emphasis: { itemStyle: { color: '#fff' } }
                }]
            };
        }, [particles, config3d]);

        return (
            <ReactECharts
                option={option}
                style={{ height: '100%', width: '100%' }}
                notMerge={true}
                lazyUpdate={true}
            />
        );
    };

    if (loading) return <div className="loader-container"><div className="spinner"></div></div>;

    const ProcessingOverlay = () => (
        <div className="spinner-overlay" style={{
            position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(2,6,23,0.9)', zIndex: 9999,
            display: 'flex', flexDirection: 'column', gap: '1.5rem',
            borderRadius: 0, width: '100%', height: '100%'
        }}>
            <div className="spinner"></div>
            <div style={{ color: '#60a5fa', fontSize: '1.2rem', fontWeight: '500', animation: 'pulse 2s infinite' }}>{processStep}</div>
        </div>
    );

    if (view === 'settings') {
        if (!configSim) return <div className="loader-container"><div className="spinner"></div><p>Loading Configuration...</p></div>;
        return (
            <div className="app-container">
                {isProcessing && <ProcessingOverlay />}
                <header className="header glass" style={{ padding: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>


                    <div><h1>Dataset Management</h1><p>Soil Samples & Test Parameters</p></div>
                    <button className="btn btn-secondary" onClick={() => setView('dashboard')}><Home size={18} /> Dashboard</button>
                </header>
                <div className="main-content" style={{ gridTemplateColumns: 'minmax(300px, 1fr) 1fr', gap: '1.5rem' }}>
                    <div className="soil-props" style={{ height: 'fit-content' }}>
                        <div className="prop-card glass">
                            <h3><Globe size={20} color="#60a5fa" /> Test Configuration</h3>
                            <div className="control-group"><label>Confining Stress σ₃ (Pa)</label><input type="number" value={configSim.test_parameters.confining_pressure} onChange={e => setConfigSim({ ...configSim, test_parameters: { ...configSim.test_parameters, confining_pressure: parseFloat(e.target.value) } })} /></div>
                            <div className="control-group"><label>Erosion Threshold (Pa)</label><input type="number" value={configSim.test_parameters.erosion_pressure} onChange={e => setConfigSim({ ...configSim, test_parameters: { ...configSim.test_parameters, erosion_pressure: parseFloat(e.target.value) } })} /></div>
                        </div>
                        <div className="prop-card glass">
                            <h3><Activity size={20} color="#61dafb" /> Mechanical Properties</h3>
                            <div className="control-group"><label>Initial Void Ratio e₀</label><input type="number" step="0.01" value={configSim.pre_erosion.void_ratio} onChange={e => setConfigSim({ ...configSim, pre_erosion: { ...configSim.pre_erosion, void_ratio: parseFloat(e.target.value) } })} /></div>
                            <div className="control-group"><label>Internal Friction Angle φ'</label><input type="number" step="0.5" value={configSim.pre_erosion.friction_angle_deg} onChange={e => setConfigSim({ ...configSim, pre_erosion: { ...configSim.pre_erosion, friction_angle_deg: parseFloat(e.target.value) } })} /></div>
                        </div>
                    </div>
                    <div className="soil-props">
                        <div className="prop-card glass">
                            <h3><Droplets size={20} color="#f87171" /> Post-Erosion Variance</h3>
                            <div className="control-group"><label>Modified Void Ratio</label><input type="number" step="0.01" value={configSim.post_erosion.void_ratio} onChange={e => setConfigSim({ ...configSim, post_erosion: { ...configSim.post_erosion, void_ratio: parseFloat(e.target.value) } })} /></div>
                            <div className="control-group"><label>Degraded Cohesion c' (Pa)</label><input type="number" value={configSim.post_erosion.cohesion} onChange={e => setConfigSim({ ...configSim, post_erosion: { ...configSim.post_erosion, cohesion: parseFloat(e.target.value) } })} /></div>
                        </div>
                        <div className="prop-card glass" style={{ marginTop: 'auto', border: configSim?.is_template ? '2px solid var(--primary)' : '1px solid var(--surface-border)', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ fontSize: '0.75rem', color: configSim?.is_template ? 'var(--primary)' : 'var(--text-muted)', fontWeight: 'bold', letterSpacing: '0.05em' }}>
                                    {configSim?.is_template ? "BASELINE TEMPLATE ACTIVE" : "CUSTOM DYNAMIC CONFIG ACTIVE"}
                                </span>
                                {configSim?.is_template && <Database size={14} color="var(--primary)" />}
                            </div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                                <button className="btn btn-primary" style={{ width: '100%' }} onClick={saveConfigSim}>
                                    <Save size={18} /> Apply Changes & Run Simulation
                                </button>
                                <button className="btn btn-danger" style={{ width: '100%' }} onClick={resetToOriginal}>

                                    <RotateCcw size={18} /> Reset to Baseline
                                </button>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginTop: '0.5rem', borderTop: '1px solid var(--surface-border)', paddingTop: '1.25rem' }}>
                                <label className="btn btn-secondary btn-mini" style={{ cursor: 'pointer' }}>
                                    <Upload size={16} /> Load JSON
                                    <input type="file" style={{ display: 'none' }} onChange={e => { const r = new FileReader(); r.onload = ev => { setConfigSim(JSON.parse(ev.target.result)); alert("Custom Dataset Loaded. Click 'Apply' to finalize."); }; r.readAsText(e.target.files[0]); }} />
                                </label>
                                <button className="btn btn-secondary btn-mini" onClick={() => { const b = new Blob([JSON.stringify(configSim, null, 4)], { type: 'application/json' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'sim_config_export.json'; a.click(); }}>
                                    <FileJson size={16} /> Export JSON
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    if (view === 'visualizer') {
        return (
            <div className="app-container">
                <header className="header glass" style={{ padding: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div><h1>3D Particle Dynamics</h1><p>High-Fidelity DEM Preview</p></div>
                    <button className="btn btn-secondary" onClick={() => setView('dashboard')}><Home size={18} /> Dashboard</button>
                </header>
                <div className="main-content" style={{ gridTemplateColumns: 'minmax(330px, 350px) 1fr', gap: '1.5rem' }}>
                    <div className="soil-props" style={{ height: 'fit-content' }}>
                        <div className="prop-card glass">
                            <h3><Box size={20} color="#60a5fa" /> Sample Geometry</h3>
                            <div className="control-group"><label>Specimen Height (mm): {config3d.height}</label><input type="range" min="0.5" max="3.0" step="0.1" value={config3d.height} onChange={e => { const c = { ...config3d, height: parseFloat(e.target.value) }; setConfig3d(c); fetchParticles(c); }} /></div>
                            <div className="control-group"><label>Sample Radius (mm): {config3d.radius}</label><input type="range" min="0.2" max="1.5" step="0.05" value={config3d.radius} onChange={e => { const c = { ...config3d, radius: parseFloat(e.target.value) }; setConfig3d(c); fetchParticles(c); }} /></div>
                            <div className="control-group"><label>Point Cloud Density: {config3d.num_particles}</label><input type="range" min="50" max="2000" step="10" value={config3d.num_particles} onChange={e => { const c = { ...config3d, num_particles: parseInt(e.target.value) }; setConfig3d(c); fetchParticles(c); }} /></div>
                        </div>
                        <div className="prop-card glass">
                            <h3><Activity size={20} color="#f87171" /> Rendering Style</h3>
                            <div className="control-group" style={{ display: 'flex', justifyContent: 'space-between' }}><label>Base:</label><input type="color" value={config3d.colors.start} onChange={e => setConfig3d({ ...config3d, colors: { ...config3d.colors, start: e.target.value } })} /></div>
                            <div className="control-group" style={{ display: 'flex', justifyContent: 'space-between' }}><label>Apex:</label><input type="color" value={config3d.colors.end} onChange={e => setConfig3d({ ...config3d, colors: { ...config3d.colors, end: e.target.value } })} /></div>
                            <div className="control-group" style={{ display: 'flex', flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: '0.5rem' }}>
                                <label style={{ margin: 0 }}>Auto Rotate</label>
                                <button
                                    className={`btn btn-mini ${autoRotate ? 'btn-primary' : 'btn-secondary'}`}
                                    onClick={() => setAutoRotate(!autoRotate)}
                                    style={{ width: '60px', borderRadius: '20px' }}
                                >
                                    {autoRotate ? "ON" : "OFF"}
                                </button>
                            </div>
                            <div style={{ marginTop: '1.25rem', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                                <button className="btn btn-primary" onClick={saveConfig3d}><Save size={16} /> Set Default</button>
                                <button className="btn btn-secondary" onClick={() => {
                                    const canvas = document.querySelector('canvas');
                                    if (canvas) {
                                        const uri = canvas.toDataURL('image/png');
                                        const l = document.createElement('a');
                                        l.href = uri;
                                        l.download = 'DEM_Snapshot.png';
                                        l.click();
                                    }
                                }}><Camera size={16} /> Capture</button>
                            </div>
                        </div>
                    </div>
                    <div className="visualizer-card glass" style={{ height: 'calc(100vh - 250px)', minHeight: '600px', padding: 0, position: 'relative', overflow: 'hidden' }}>
                        {fetchingParticles && <div className="spinner-overlay"><div className="spinner"></div></div>}
                        <ThreeDScene
                            particles={particles}
                            config3d={config3d}
                            key={`viz-3d-${config3d.colors.start}-${config3d.colors.end}-${particles.length}`}
                        />
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="app-container">
            {isProcessing && <ProcessingOverlay />}
            <header className="header glass">
                <h1>Cyclic Triaxial Simulation Engine</h1>
                <p>Advanced Research Platform for Soil Liquefaction & Internal Erosion</p>
                <div style={{ display: 'flex', gap: '1.25rem', justifyContent: 'center', marginTop: '2rem' }}>
                    <button className="btn btn-secondary" style={{ padding: '0.8rem 2rem' }} onClick={() => setView('settings')}><Database size={18} /> Manage Dataset</button>
                    <button className="btn btn-primary" style={{ padding: '0.8rem 2rem' }} onClick={() => setView('visualizer')}><Maximize2 size={18} /> 3D Analysis</button>
                    <button className="btn btn-danger" style={{ padding: '0.8rem 2rem', background: 'linear-gradient(45deg, #1e293b, #ef4444)', border: 'none' }} onClick={launchPFC3D}><Layers size={18} /> PFC3D Pipeline</button>
                </div>
            </header>


            <div className="stats-grid">
                {data?.stats.map((stat, i) => (<div key={i} className="stat-card glass"><div className="stat-value">{stat.value}</div><div className="stat-label">{stat.label}</div></div>))}
            </div>

            <div className="main_content_container" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginTop: '2rem', alignItems: 'start' }}>
                <div className="soil-props" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    <div className="prop-card glass pre">
                        <h3><Activity size={24} color="#60a5fa" /> Original Sample</h3>
                        <div>{Object.entries(data?.pre_props || {}).map(([k, v], i) => (<div key={i} className="prop-row"><span className="label">{k}</span><span className="val">{v}</span></div>))}</div>
                    </div>
                    <div className="prop-card glass post">
                        <h3><Droplets size={24} color="#f87171" /> After Hydro-Erosion</h3>
                        <div>{Object.entries(data?.post_props || {}).map(([k, v], i) => (<div key={i} className="prop-row"><span className="label">{k}</span><span className="val">{v}</span></div>))}</div>
                    </div>
                </div>

                <div className="visualizer-card glass" style={{ height: '580px', position: 'relative', overflow: 'hidden', padding: 0, border: '1px solid rgba(255,255,255,0.1)' }}>
                    <div style={{ position: 'absolute', top: '20px', left: '25px', right: '25px', zIndex: '20', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <div>
                            <h3 style={{ margin: 0, textShadow: '0 2px 10px rgba(0,0,0,1)', color: '#fff', fontSize: '1.4rem' }}>3D Particle State</h3>
                            <p style={{ margin: 0, fontSize: '0.9rem', color: '#60a5fa', fontWeight: 'bold' }}>Dynamic DEM Preview</p>
                        </div>
                        <button className="btn btn-primary btn-mini" onClick={() => setView('visualizer')}>
                            <Maximize2 size={16} /> Advanced Analysis
                        </button>
                    </div>
                    {fetchingParticles && <div className="spinner-overlay" style={{ background: 'rgba(2,6,23,0.8)' }}><div className="spinner"></div></div>}
                    <div style={{ width: '100%', height: '100%', position: 'relative', overflow: 'hidden' }}>
                        <ThreeDScene
                            particles={particles}
                            config3d={config3d}
                            key={`home-3d-${config3d.colors.start}-${config3d.colors.end}-${particles.length}`}
                        />
                    </div>
                </div>
            </div>

            <h2 style={{ marginTop: '2.5rem', opacity: 0.9 }}><BarChart3 size={24} /> Analytical Results Summary</h2>
            <div className="table-container glass" style={{ marginTop: '1rem' }}>
                <table>
                    <thead><tr><th>CSR</th><th>σd (kPa)</th><th>Initial Nf</th><th>Degraded Nf</th><th>Variance (%)</th></tr></thead>
                    <tbody>{data?.table_rows.map((row, i) => (<tr key={i}><td>{row.csr}</td><td>{row.sigma_d}</td><td>{row.nf_pre}</td><td style={{ color: '#f87171' }}>{row.nf_post}</td><td className={`reduction ${row.reduction > 25 ? 'high' : ''}`}>-{row.reduction}%</td></tr>))}</tbody>
                </table>
            </div>

            <div className="plots-grid" style={{ marginTop: '2rem' }}>
                {data?.plots.map((plot, i) => (
                    <div key={i} className="plot-item glass">
                        <img src={`/plots/${plot.filename}?t=${plotTimestamp}`} alt={plot.title} loading="lazy" />
                        <div className="plot-item-info"><h4>{plot.title}</h4><p>{plot.desc}</p></div>
                    </div>
                ))}

            </div>

            <div className="controls glass" style={{ marginTop: '3rem', padding: '2.5rem' }}>
                <button className="btn btn-primary" onClick={runSimulation} disabled={running} style={{ padding: '1.2rem 2.5rem', fontSize: '1.1rem' }}>
                    {running ? "Analyzing All Conditions..." : "Launch Simulation Batch Pipeline"}
                </button>
                <div style={{ display: 'flex', gap: '1rem', width: '100%', justifyContent: 'center', marginTop: '0.5rem' }}>
                    <a href="/report" target="_blank" className="btn btn-secondary"><Download size={20} /> Report PDF</a>
                    <a href="/csv" className="btn btn-secondary"><FileJson size={20} /> Dataset Export</a>
                </div>
            </div>
        </div>
    );
}

export default App;
