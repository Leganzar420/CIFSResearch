import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar, ScatterPlot, Scatter, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';
import { Play, Pause, RotateCcw, TrendingUp, Brain, Lightbulb, Target } from 'lucide-react';

const CIFSAnalyzer = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [currentIteration, setCurrentIteration] = useState(0);
  const [simulationData, setSimulationData] = useState([]);
  const [banditStats, setBanditStats] = useState({
    pivot: { uses: 0, success_rate: 0.5 },
    refine: { uses: 0, success_rate: 0.5 },
    combine: { uses: 0, success_rate: 0.5 }
  });
  const [currentIdea, setCurrentIdea] = useState("");
  const [activeTab, setActiveTab] = useState('overview');

  // Simulate CIFS iterations
  const simulateIteration = () => {
    const iteration = currentIteration + 1;
    
    // Simulate metric evolution
    const novelty = Math.max(0, Math.min(1, 0.3 + 0.4 * Math.sin(iteration * 0.3) + Math.random() * 0.2));
    const coherence = Math.max(0, Math.min(1, 0.5 + 0.3 * Math.cos(iteration * 0.2) + Math.random() * 0.15));
    const evidence = Math.max(0, Math.min(1, 0.6 - 0.2 * (iteration / 10) + Math.random() * 0.2));
    const domain_validity = Math.max(0, Math.min(1, 0.4 + 0.3 * Math.sin(iteration * 0.1) + Math.random() * 0.15));
    
    const weights = [
      0.2 + 0.3 * Math.min(1, iteration / 10), // novelty weight increases
      0.3, // coherence constant
      0.4 - 0.2 * Math.min(1, iteration / 10), // evidence decreases
      0.3 - 0.1 * Math.min(1, iteration / 10)  // domain decreases
    ];
    const total_weight = weights.reduce((a, b) => a + b, 0);
    const normalized_weights = weights.map(w => w / total_weight);
    
    const overall_reward = normalized_weights[0] * novelty + normalized_weights[1] * coherence + 
                          normalized_weights[2] * evidence + normalized_weights[3] * domain_validity;
    
    // Simulate action selection (Thompson sampling simulation)
    const actions = ['pivot', 'refine', 'combine'];
    const action = actions[Math.floor(Math.random() * actions.length)];
    
    // Generate simulated idea text based on action
    const ideaTemplates = {
      pivot: [
        "Quantum coherence in biological photosynthesis mirrors plasma confinement dynamics",
        "Network topology principles applied to fluid dynamics yield novel turbulence models",
        "Statistical mechanics of social systems reveals emergence patterns in complex networks"
      ],
      refine: [
        "Enhanced plasma confinement through magnetic field optimization demonstrates improved stability",
        "Leidenfrost effect applications in thermal management systems show promising results",
        "Bio-inspired algorithms for pattern recognition achieve superior performance metrics"
      ],
      combine: [
        "Hybrid quantum-classical systems leverage both coherence and decoherence for computation",
        "Multi-scale modeling combines molecular dynamics with continuum mechanics",
        "Interdisciplinary approach merges information theory with thermodynamic principles"
      ]
    };
    
    const newIdea = ideaTemplates[action][Math.floor(Math.random() * ideaTemplates[action].length)];
    setCurrentIdea(newIdea);
    
    // Update bandit statistics
    setBanditStats(prev => {
      const newStats = { ...prev };
      newStats[action].uses += 1;
      if (overall_reward > 0.6) {
        newStats[action].success_rate = Math.min(0.95, newStats[action].success_rate + 0.05);
      } else {
        newStats[action].success_rate = Math.max(0.05, newStats[action].success_rate - 0.03);
      }
      return newStats;
    });
    
    const newDataPoint = {
      iteration,
      novelty: novelty * 100,
      coherence: coherence * 100,
      evidence: evidence * 100,
      domain_validity: domain_validity * 100,
      overall_reward: overall_reward * 100,
      action,
      idea: newIdea.substring(0, 50) + "...",
      weights: {
        novelty: normalized_weights[0],
        coherence: normalized_weights[1],
        evidence: normalized_weights[2],
        domain_validity: normalized_weights[3]
      },
      breakthrough: overall_reward > 0.8 && Math.random() > 0.7
    };
    
    setSimulationData(prev => [...prev, newDataPoint]);
    setCurrentIteration(iteration);
  };

  // Auto-run simulation
  useEffect(() => {
    let interval;
    if (isRunning && currentIteration < 15) {
      interval = setInterval(simulateIteration, 1500);
    } else if (currentIteration >= 15) {
      setIsRunning(false);
    }
    return () => clearInterval(interval);
  }, [isRunning, currentIteration]);

  const resetSimulation = () => {
    setCurrentIteration(0);
    setSimulationData([]);
    setBanditStats({
      pivot: { uses: 0, success_rate: 0.5 },
      refine: { uses: 0, success_rate: 0.5 },
      combine: { uses: 0, success_rate: 0.5 }
    });
    setCurrentIdea("");
    setIsRunning(false);
  };

  const latestData = simulationData[simulationData.length - 1] || {};
  const radarData = simulationData.length > 0 ? [
    { metric: 'Novelty', value: latestData.novelty || 0 },
    { metric: 'Coherence', value: latestData.coherence || 0 },
    { metric: 'Evidence', value: latestData.evidence || 0 },
    { metric: 'Domain', value: latestData.domain_validity || 0 }
  ] : [];

  const banditData = Object.entries(banditStats).map(([action, stats]) => ({
    action: action.charAt(0).toUpperCase() + action.slice(1),
    uses: stats.uses,
    success_rate: stats.success_rate * 100
  }));

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mb-2">
            CIFS Framework Analyzer
          </h1>
          <p className="text-slate-300 text-lg">Creative Idea Formation System - Real-time Analysis</p>
        </div>

        {/* Controls */}
        <div className="flex justify-center gap-4 mb-8">
          <button
            onClick={() => setIsRunning(!isRunning)}
            className={`flex items-center gap-2 px-6 py-3 rounded-lg font-semibold transition-all ${
              isRunning 
                ? 'bg-red-600 hover:bg-red-700' 
                : 'bg-green-600 hover:bg-green-700'
            }`}
            disabled={currentIteration >= 15 && !isRunning}
          >
            {isRunning ? <Pause size={20} /> : <Play size={20} />}
            {isRunning ? 'Pause' : 'Start'} Simulation
          </button>
          <button
            onClick={resetSimulation}
            className="flex items-center gap-2 px-6 py-3 bg-slate-600 hover:bg-slate-700 rounded-lg font-semibold transition-all"
          >
            <RotateCcw size={20} />
            Reset
          </button>
        </div>

        {/* Status Display */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
            <div className="flex items-center gap-3 mb-4">
              <TrendingUp className="text-blue-400" size={24} />
              <h3 className="text-xl font-semibold">Progress</h3>
            </div>
            <p className="text-3xl font-bold text-blue-400">{currentIteration}/15</p>
            <p className="text-slate-300">Iterations Complete</p>
          </div>
          
          <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
            <div className="flex items-center gap-3 mb-4">
              <Brain className="text-purple-400" size={24} />
              <h3 className="text-xl font-semibold">Current Reward</h3>
            </div>
            <p className="text-3xl font-bold text-purple-400">
              {latestData.overall_reward ? `${latestData.overall_reward.toFixed(1)}%` : '--'}
            </p>
            <p className="text-slate-300">Overall Performance</p>
          </div>
          
          <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
            <div className="flex items-center gap-3 mb-4">
              <Target className="text-green-400" size={24} />
              <h3 className="text-xl font-semibold">Last Action</h3>
            </div>
            <p className="text-3xl font-bold text-green-400">
              {latestData.action ? latestData.action.toUpperCase() : '--'}
            </p>
            <p className="text-slate-300">Strategy Used</p>
          </div>
        </div>

        {/* Current Idea Display */}
        {currentIdea && (
          <div className="bg-gradient-to-r from-blue-900/50 to-purple-900/50 backdrop-blur rounded-lg p-6 mb-8 border border-blue-500/30">
            <div className="flex items-center gap-3 mb-4">
              <Lightbulb className="text-yellow-400" size={24} />
              <h3 className="text-xl font-semibold">Current Idea</h3>
              {latestData.breakthrough && (
                <span className="px-3 py-1 bg-yellow-500 text-black rounded-full text-sm font-bold">
                  BREAKTHROUGH!
                </span>
              )}
            </div>
            <p className="text-lg leading-relaxed">{currentIdea}</p>
          </div>
        )}

        {/* Tabs */}
        <div className="flex space-x-1 mb-6 bg-slate-800/30 p-1 rounded-lg">
          {['overview', 'metrics', 'bandit', 'analysis'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-3 rounded-md font-medium transition-all ${
                activeTab === tab
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-300 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Reward Evolution */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Reward Evolution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={simulationData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis dataKey="iteration" stroke="#9CA3AF" />
                  <YAxis stroke="#9CA3AF" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1F2937', 
                      border: '1px solid #374151',
                      borderRadius: '8px'
                    }}
                  />
                  <Line type="monotone" dataKey="overall_reward" stroke="#8B5CF6" strokeWidth={3} dot={{ fill: '#8B5CF6' }} />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Current Metrics Radar */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Current Metrics</h3>
              {radarData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <RadarChart data={radarData}>
                    <PolarGrid stroke="#374151" />
                    <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12, fill: '#9CA3AF' }} />
                    <PolarRadiusAxis 
                      angle={90} 
                      domain={[0, 100]} 
                      tick={{ fontSize: 10, fill: '#9CA3AF' }}
                    />
                    <Radar
                      name="Metrics"
                      dataKey="value"
                      stroke="#10B981"
                      fill="#10B981"
                      fillOpacity={0.3}
                      strokeWidth={2}
                    />
                  </RadarChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-[300px] flex items-center justify-center text-slate-400">
                  Start simulation to see metrics
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'metrics' && (
          <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
            <h3 className="text-xl font-semibold mb-4">Detailed Metrics Evolution</h3>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={simulationData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="iteration" stroke="#9CA3AF" />
                <YAxis stroke="#9CA3AF" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1F2937', 
                    border: '1px solid #374151',
                    borderRadius: '8px'
                  }}
                />
                <Legend />
                <Line type="monotone" dataKey="novelty" stroke="#F59E0B" strokeWidth={2} name="Novelty" />
                <Line type="monotone" dataKey="coherence" stroke="#3B82F6" strokeWidth={2} name="Coherence" />
                <Line type="monotone" dataKey="evidence" stroke="#EF4444" strokeWidth={2} name="Evidence" />
                <Line type="monotone" dataKey="domain_validity" stroke="#10B981" strokeWidth={2} name="Domain Validity" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}

        {activeTab === 'bandit' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Action Usage */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Action Usage</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={banditData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis dataKey="action" stroke="#9CA3AF" />
                  <YAxis stroke="#9CA3AF" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1F2937', 
                      border: '1px solid #374151',
                      borderRadius: '8px'
                    }}
                  />
                  <Bar dataKey="uses" fill="#8B5CF6" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Success Rates */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Success Rates</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={banditData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis dataKey="action" stroke="#9CA3AF" />
                  <YAxis stroke="#9CA3AF" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1F2937', 
                      border: '1px solid #374151',
                      borderRadius: '8px'
                    }}
                  />
                  <Bar dataKey="success_rate" fill="#10B981" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === 'analysis' && (
          <div className="space-y-6">
            {/* Weight Evolution */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Weight Evolution (Curriculum Learning)</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={simulationData.map((d, i) => ({
                  iteration: i + 1,
                  novelty_weight: d.weights?.novelty * 100 || 0,
                  coherence_weight: d.weights?.coherence * 100 || 0,
                  evidence_weight: d.weights?.evidence * 100 || 0,
                  domain_weight: d.weights?.domain_validity * 100 || 0
                }))}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis dataKey="iteration" stroke="#9CA3AF" />
                  <YAxis stroke="#9CA3AF" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#1F2937', 
                      border: '1px solid #374151',
                      borderRadius: '8px'
                    }}
                  />
                  <Legend />
                  <Line type="monotone" dataKey="novelty_weight" stroke="#F59E0B" strokeWidth={2} name="Novelty Weight" />
                  <Line type="monotone" dataKey="coherence_weight" stroke="#3B82F6" strokeWidth={2} name="Coherence Weight" />
                  <Line type="monotone" dataKey="evidence_weight" stroke="#EF4444" strokeWidth={2} name="Evidence Weight" />
                  <Line type="monotone" dataKey="domain_weight" stroke="#10B981" strokeWidth={2} name="Domain Weight" />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Key Insights */}
            <div className="bg-slate-800/50 backdrop-blur rounded-lg p-6 border border-slate-700">
              <h3 className="text-xl font-semibold mb-4">Key Insights</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h4 className="text-lg font-semibold text-blue-400 mb-2">Curriculum Learning</h4>
                  <p className="text-slate-300">
                    The system starts with high evidence weight to ensure grounding, then gradually increases 
                    novelty weight to encourage creative exploration as confidence builds.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-semibold text-purple-400 mb-2">Multi-Armed Bandit</h4>
                  <p className="text-slate-300">
                    Thompson sampling with UCB exploration balances exploitation of successful strategies 
                    with exploration of new approaches, adapting to performance feedback.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-semibold text-green-400 mb-2">Hierarchical Coherence</h4>
                  <p className="text-slate-300">
                    Multi-level coherence evaluation ensures ideas are consistent at sentence, paragraph, 
                    and document levels using natural language inference.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-semibold text-yellow-400 mb-2">Breakthrough Detection</h4>
                  <p className="text-slate-300">
                    Statistical analysis using z-scores and trend detection identifies significant 
                    improvements, potentially signaling important discoveries.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center mt-12 text-slate-400">
          <p>Enhanced CIFS Framework - Combining AI, Game Theory, and Scientific Discovery</p>
        </div>
      </div>
    </div>
  );
};

export default CIFSAnalyzer;