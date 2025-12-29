import React from 'react';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { AlertTriangle, Info, AlertCircle } from 'lucide-react';

const FindingsTable = ({ findings }) => {
  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'high':
        return <AlertCircle className="w-4 h-4 text-red-400" />;
      case 'medium':
        return <AlertTriangle className="w-4 h-4 text-yellow-400" />;
      case 'low':
        return <Info className="w-4 h-4 text-blue-400" />;
      default:
        return null;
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

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-400';
    if (confidence >= 0.6) return 'text-yellow-400';
    return 'text-orange-400';
  };

  if (!findings || findings.length === 0) {
    return (
      <div className="text-center py-8 text-gray-400" data-testid="no-findings">
        <Info className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p>No optimization opportunities found</p>
      </div>
    );
  }

  return (
    <div className="space-y-4" data-testid="findings-list">
      {findings.map((finding, index) => (
        <div
          key={`${finding.resource_id}-${index}`}
          className="border border-gray-800 rounded-lg p-4 hover:border-gray-700 transition-colors"
          data-testid={`finding-${index}`}
        >
          <div className="flex items-start justify-between mb-3">
            <div className="flex items-start gap-3 flex-1">
              <div className="mt-0.5">
                {getSeverityIcon(finding.severity)}
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <h4 className="font-semibold text-white" data-testid={`finding-description-${index}`}>
                    {finding.description}
                  </h4>
                  <Badge variant="outline" className={getSeverityColor(finding.severity)}>
                    {finding.severity}
                  </Badge>
                  <Badge variant="outline" className="bg-gray-800 text-gray-300">
                    {finding.resource_kind}
                  </Badge>
                </div>
                <p className="text-sm text-gray-400 mb-2">
                  Resource ID: <code className="text-xs bg-gray-800 px-1.5 py-0.5 rounded">{finding.resource_id}</code>
                </p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-lg font-bold text-green-400">
                ${finding.potential_savings_monthly.toFixed(2)}
              </div>
              <div className="text-xs text-gray-500">monthly</div>
            </div>
          </div>

          <div className="mb-3">
            <div className="flex items-center justify-between mb-1">
              <span className="text-xs text-gray-400">Confidence Score</span>
              <span className={`text-xs font-mono font-semibold ${getConfidenceColor(finding.confidence)}`}>
                {(finding.confidence * 100).toFixed(0)}%
              </span>
            </div>
            <Progress 
              value={finding.confidence * 100} 
              className="h-1.5"
            />
          </div>

          <div className="bg-gray-900/50 rounded-md p-3 border border-gray-800">
            <div className="flex items-start gap-2">
              <Info className="w-4 h-4 text-blue-400 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-xs font-semibold text-blue-400 mb-1">Recommendation</p>
                <p className="text-sm text-gray-300" data-testid={`finding-recommendation-${index}`}>
                  {finding.recommendation}
                </p>
              </div>
            </div>
          </div>

          <div className="mt-2 text-xs text-gray-500">
            Rule: {finding.rule_triggered}
          </div>
        </div>
      ))}
    </div>
  );
};

export default FindingsTable;
