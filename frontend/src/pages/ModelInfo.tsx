import { useGetModelInfo } from '@hooks/useApi'
import { Brain, Database, Cpu, Target } from 'lucide-react'
import LoadingSpinner from '@components/Common/LoadingSpinner'
import ErrorMessage from '@components/Common/ErrorMessage'

export default function ModelInfo() {
  const { data: modelInfo, loading, error } = useGetModelInfo()

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Model Information</h1>
        <p className="text-gray-600">
          Detailed specifications of the ML model used for comment classification
        </p>
      </div>

      {error && <ErrorMessage message={error} />}

      {loading ? (
        <LoadingSpinner />
      ) : modelInfo ? (
        <>
          {/* Model Overview */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Basic Info */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center gap-3 mb-6">
                <Brain className="w-8 h-8 text-blue-600" />
                <h2 className="text-2xl font-bold text-gray-900">Model Overview</h2>
              </div>

              <div className="space-y-4">
                <div>
                  <p className="text-sm text-gray-600 mb-1">Model Name</p>
                  <p className="text-lg font-semibold text-gray-900">{modelInfo.model_name}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Version</p>
                  <p className="text-lg font-semibold text-gray-900">{modelInfo.version}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Description</p>
                  <p className="text-gray-700">{modelInfo.description}</p>
                </div>
              </div>
            </div>

            {/* Input/Output */}
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <div className="flex items-center gap-3 mb-6">
                <Cpu className="w-8 h-8 text-green-600" />
                <h2 className="text-xl font-bold text-gray-900">I/O Specification</h2>
              </div>

              <div className="space-y-4">
                <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                  <p className="text-xs text-green-600 font-semibold mb-1">INPUT</p>
                  <p className="text-gray-900 font-medium">{modelInfo.input_type}</p>
                  <p className="text-sm text-gray-600 mt-2">
                    Raw YouTube comment text (supports various languages)
                  </p>
                </div>

                <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
                  <p className="text-xs text-blue-600 font-semibold mb-1">OUTPUT</p>
                  <p className="text-gray-900 font-medium">{modelInfo.output_type}</p>
                  <p className="text-sm text-gray-600 mt-2">
                    Predicted class label and decision score
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Classification Classes */}
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center gap-3 mb-6">
              <Target className="w-8 h-8 text-purple-600" />
              <h2 className="text-xl font-bold text-gray-900">Classification Classes</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {modelInfo.classes.map((cls) => (
                <div
                  key={cls}
                  className={`rounded-lg p-4 border-2 ${
                    cls === 'SAFE'
                      ? 'bg-green-50 border-green-300'
                      : 'bg-red-50 border-red-300'
                  }`}
                >
                  <p className={`font-bold text-lg ${
                    cls === 'SAFE' ? 'text-green-700' : 'text-red-700'
                  }`}>
                    {cls}
                  </p>
                  <p className={`text-sm mt-1 ${
                    cls === 'SAFE' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {cls === 'SAFE'
                      ? 'Normal comment without promotion'
                      : 'Suspected online gambling promotion'}
                  </p>
                </div>
              ))}
            </div>
          </div>

          {/* Evaluation Metrics */}
          <div className="bg-white rounded-lg border border-gray-200 p-6">
            <div className="flex items-center gap-3 mb-6">
              <Database className="w-8 h-8 text-orange-600" />
              <h2 className="text-xl font-bold text-gray-900">Evaluation Metrics</h2>
            </div>

            {modelInfo.accuracy || modelInfo.precision || modelInfo.recall || modelInfo.f1_score ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {modelInfo.accuracy && (
                  <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-4 border border-blue-200">
                    <p className="text-sm text-blue-600 font-semibold mb-2">ACCURACY</p>
                    <p className="text-2xl font-bold text-blue-900">{(modelInfo.accuracy * 100).toFixed(2)}%</p>
                  </div>
                )}
                {modelInfo.precision && (
                  <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-4 border border-green-200">
                    <p className="text-sm text-green-600 font-semibold mb-2">PRECISION</p>
                    <p className="text-2xl font-bold text-green-900">{(modelInfo.precision * 100).toFixed(2)}%</p>
                  </div>
                )}
                {modelInfo.recall && (
                  <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-4 border border-purple-200">
                    <p className="text-sm text-purple-600 font-semibold mb-2">RECALL</p>
                    <p className="text-2xl font-bold text-purple-900">{(modelInfo.recall * 100).toFixed(2)}%</p>
                  </div>
                )}
                {modelInfo.f1_score && (
                  <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg p-4 border border-orange-200">
                    <p className="text-sm text-orange-600 font-semibold mb-2">F1-SCORE</p>
                    <p className="text-2xl font-bold text-orange-900">{(modelInfo.f1_score * 100).toFixed(2)}%</p>
                  </div>
                )}
              </div>
            ) : (
              <div className="bg-gray-50 rounded-lg p-6 text-center border border-gray-200">
                <p className="text-gray-600">Evaluation metrics will be loaded from model evaluation results.</p>
              </div>
            )}
          </div>

          {/* Architecture & Features */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Model Architecture</h3>
              <ul className="space-y-3 text-sm text-gray-700">
                <li className="flex gap-3">
                  <span className="text-blue-600 font-bold">1.</span>
                  <span><strong>Feature Extraction:</strong> TF-IDF Vectorization</span>
                </li>
                <li className="flex gap-3">
                  <span className="text-blue-600 font-bold">2.</span>
                  <span><strong>Classification:</strong> Linear Support Vector Machine (LinearSVC)</span>
                </li>
                <li className="flex gap-3">
                  <span className="text-blue-600 font-bold">3.</span>
                  <span><strong>Pipeline:</strong> End-to-end scikit-learn Pipeline</span>
                </li>
              </ul>
            </div>

            <div className="bg-white rounded-lg border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Research & Implementation</h3>
              <ul className="space-y-3 text-sm text-gray-700">
                <li>• Scikit-learn based machine learning pipeline</li>
                <li>• Binary classification: Safe vs. Suspected Promotion</li>
                <li>• Supports multiple languages and text variations</li>
                <li>• Optimized for YouTube comment moderation</li>
                <li>• Model decision scores available for risk assessment</li>
              </ul>
            </div>
          </div>

          {/* Technical Details */}
          <div className="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-lg border border-indigo-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Technical Implementation</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm text-gray-700">
              <div>
                <p className="font-semibold text-gray-900 mb-2">• Model Loading</p>
                <p className="text-gray-600">
                  Model is loaded from pickle file during backend startup. Pickle format preserves the complete pipeline including vectorizer and classifier.
                </p>
              </div>
              <div>
                <p className="font-semibold text-gray-900 mb-2">• Preprocessing</p>
                <p className="text-gray-600">
                  Text undergoes cleaning and normalization before feature extraction. Same preprocessing applied during both training and inference.
                </p>
              </div>
              <div>
                <p className="font-semibold text-gray-900 mb-2">• Decision Function</p>
                <p className="text-gray-600">
                  LinearSVC provides raw decision scores which are normalized to 0-1 risk scores for interpretability.
                </p>
              </div>
              <div>
                <p className="font-semibold text-gray-900 mb-2">• API Integration</p>
                <p className="text-gray-600">
                  Model inference handled exclusively by backend. Frontend receives classification results without direct model access.
                </p>
              </div>
            </div>
          </div>

          {/* Disclaimer */}
          <div className="bg-yellow-50 rounded-lg border border-yellow-300 p-6">
            <h3 className="text-lg font-semibold text-yellow-900 mb-3">Important Notes</h3>
            <ul className="space-y-2 text-sm text-yellow-800">
              <li>• This model is designed for research and demonstration purposes</li>
              <li>• Model performance depends on training data and hyperparameters</li>
              <li>• Decision scores are relative measures, not absolute probabilities</li>
              <li>• Human review recommended for moderation decisions</li>
              <li>• Regular model updates and retraining recommended</li>
            </ul>
          </div>
        </>
      ) : null}
    </div>
  )
}
