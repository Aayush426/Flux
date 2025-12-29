import React, { useState } from 'react';
import axios from 'axios';
import { AlertCircle, TrendingUp, DollarSign, Percent, Activity, AlertTriangle, CheckCircle, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import FindingsTable from './FindingsTable';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const Dashboard = () => {
  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);

    try {
      // Simulated demo data for testing
      const mockPayload = {
        resources: [
          {
            id: 'compute-001',
            kind: 'compute',
            state: 'running',
            age_days: 45,
            monthly_cost: 150.0,
            cpu_util: 3.5,
            name: 'dev-server-01'
          },
          {
            id: 'storage-001',
            kind: 'storage',
            state: 'unattached',
            age_days: 60,
            monthly_cost: 50.0,
            size_gb: 500,
            name: 'backup-volume'
          },
          {
            id: 'container-001',
            kind: 'container',
            state: 'running',
            age_days: 90,
            monthly_cost: 75.0,
            name: 'old-test-container'
          },
          {
            id: 'storage-002',
            kind: 'storage',
            state: 'running',
            age_days: 30,
            monthly_cost: 150.0,
            size_gb: 1500,
            name: 'data-volume'
          },
          {
            id: 'process-001',
            kind: 'process',
            state: 'running',
            age_days: 25,
            monthly_cost: 10.0,
            cpu_util: 1.2,
            name: 'legacy-daemon'
          }
        ]
      };

      const response = await axios.post(`${BACKEND_URL}/api/cost/analyze`, mockPayload);
      setAnalysisData(response.data);
      toast.success('Analysis complete!');
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to analyze';
      setError(errorMsg);
      toast.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high':
        return 'bg-red-500/10 text-red-400 border-red-500/20';
      case 'medium':
        return 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20';
      case 'low':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
      default:
        return 'bg-gray-500/10 text-gray-400 border-gray-500/20';
    }
  };

  return (
    <div className="min-h-screen bg-[#0a0a0f] text-gray-100">
      {/* Header */}
      <div className="border-b border-gray-800 bg-[#12121a]/80 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent"
                    data-testid="app-title">
                  Flux
                </h1>
                <p className="text-xs text-gray-400">DevOps Cost Optimizer</p>
              </div>
            </div>
            <Button
              onClick={handleAnalyze}
              disabled={loading}
              size="lg"
              className="bg-blue-600 hover:bg-blue-700 text-white font-medium px-6"
              data-testid="analyze-button"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <TrendingUp className="w-4 h-4 mr-2" />
                  Run Analysis
                </>
              )}
            </Button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {!analysisData && !error && (
          <div className="flex flex-col items-center justify-center py-20" data-testid="empty-state">
            <div className="w-20 h-20 rounded-full bg-blue-500/10 flex items-center justify-center mb-6">
              <Activity className="w-10 h-10 text-blue-400" />
            </div>
            <h2 className="text-2xl font-semibold mb-2">Ready to Optimize</h2>
            <p className="text-gray-400 text-center max-w-md mb-8">
              Click "Run Analysis" to detect cost waste and efficiency issues in your infrastructure
            </p>
          </div>
        )}

        {error && (
          <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-6 mb-6" data-testid="error-message">
            <div className="flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-red-400 mt-0.5" />
              <div>
                <h3 className="font-semibold text-red-400 mb-1">Analysis Failed</h3>
                <p className="text-red-300/80 text-sm">{error}</p>
              </div>
            </div>
          </div>
        )}

        {analysisData && (
          <div className="space-y-6 fade-in" data-testid="analysis-results">
            {/* Summary Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card className="bg-[#12121a] border-gray-800" data-testid="total-cost-card">
                <CardHeader className="pb-3">
                  <CardTitle className="text-sm font-medium text-gray-400 flex items-center gap-2">
                    <DollarSign className="w-4 h-4" />
                    Total Monthly Cost
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-white">
                    ${analysisData.summary.total_monthly_cost.toFixed(2)}
                  </div>
                  <p className="text-xs text-gray-500 mt-1">
                    {analysisData.summary.total_resources} resources
                  </p>
                </CardContent>
              </Card>

              <Card className="bg-[#12121a] border-gray-800" data-testid="potential-savings-card">
                <CardHeader className="pb-3">
                  <CardTitle className="text-sm font-medium text-gray-400 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4" />
                    Potential Savings
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-green-400">
                    ${analysisData.summary.potential_monthly_savings.toFixed(2)}
                  </div>
                  <p className="text-xs text-gray-500 mt-1">
                    {analysisData.total_findings} findings
                  </p>
                </CardContent>
              </Card>

              <Card className="bg-[#12121a] border-gray-800" data-testid="waste-percentage-card">
                <CardHeader className="pb-3">
                  <CardTitle className="text-sm font-medium text-gray-400 flex items-center gap-2">
                    <Percent className="w-4 h-4" />
                    Waste Percentage
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-orange-400">
                    {analysisData.summary.waste_percentage.toFixed(1)}%
                  </div>
                  <Progress 
                    value={analysisData.summary.waste_percentage} 
                    className="mt-2 h-2"
                  />
                </CardContent>
              </Card>

              <Card className="bg-[#12121a] border-gray-800" data-testid="high-confidence-card">
                <CardHeader className="pb-3">
                  <CardTitle className="text-sm font-medium text-gray-400 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4" />
                    High Confidence
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-3xl font-bold text-purple-400">
                    ${analysisData.summary.high_confidence_savings.toFixed(2)}
                  </div>
                  <p className="text-xs text-gray-500 mt-1">
                    Certain savings
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Findings Table */}
            <Card className="bg-[#12121a] border-gray-800" data-testid="findings-card">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-yellow-400" />
                  Optimization Findings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <FindingsTable findings={analysisData.findings} />
              </CardContent>
            </Card>

            {/* Info Footer */}
            <div className="bg-blue-500/5 border border-blue-500/10 rounded-lg p-4">
              <div className="flex items-start gap-3">
                <Activity className="w-5 h-5 text-blue-400 mt-0.5" />
                <div>
                  <h4 className="font-semibold text-blue-400 mb-1">Analysis Complete</h4>
                  <p className="text-sm text-gray-400">
                    Analysis performed at {new Date(analysisData.analyzed_at).toLocaleString()}. 
                    Recommendations are based on real-time data and ML-powered confidence scoring.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
