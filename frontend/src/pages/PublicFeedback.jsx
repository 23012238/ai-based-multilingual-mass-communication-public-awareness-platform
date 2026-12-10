import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle2, MessageSquare, AlertCircle } from 'lucide-react';

export const PublicFeedback = () => {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token');
  const sentimentFromUrl = searchParams.get('sentiment');
  
  const [sentiment, setSentiment] = useState(sentimentFromUrl || '');
  const [feedbackText, setFeedbackText] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);
  const [error, setError] = useState(null);

  if (!token) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
        <div className="bg-slate-800 border border-slate-700 rounded-xl p-8 max-w-md w-full text-center">
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-white mb-2">Invalid Link</h2>
          <p className="text-slate-400">
            This feedback link is invalid or missing a tracking token.
          </p>
        </div>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!sentiment) {
      setError('Please select how you felt about the message.');
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/engagement/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          token,
          sentiment,
          feedback_text: feedbackText,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to submit feedback');
      }

      setIsSuccess(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isSuccess) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
        <div className="bg-slate-800 border border-slate-700 rounded-xl p-8 max-w-md w-full text-center">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-emerald-500/20 text-emerald-500 mb-6">
            <CheckCircle2 className="w-10 h-10" />
          </div>
          <h2 className="text-2xl font-bold text-white mb-3">Thank you for your feedback!</h2>
          <p className="text-slate-400 text-lg">
            Your response has been securely recorded and helps us improve our communications.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center p-4">
      <div className="bg-slate-800 border border-slate-700 rounded-xl p-8 max-w-md w-full shadow-2xl relative overflow-hidden">
        
        {/* Decorative background glow */}
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-sky-500 via-indigo-500 to-emerald-500"></div>
        <div className="absolute -top-20 -right-20 w-40 h-40 bg-indigo-500/10 blur-3xl rounded-full"></div>
        <div className="absolute -bottom-20 -left-20 w-40 h-40 bg-sky-500/10 blur-3xl rounded-full"></div>

        <div className="relative z-10">
          <div className="flex items-center justify-center w-16 h-16 bg-slate-700/50 rounded-2xl mb-6 mx-auto">
            <MessageSquare className="w-8 h-8 text-sky-400" />
          </div>
          
          <h2 className="text-2xl font-bold text-white text-center mb-2">How was this message?</h2>
          <p className="text-slate-400 text-center mb-8">We value your input. Let us know how we did.</p>

          <form onSubmit={handleSubmit} className="space-y-6">
            
            <div className="flex gap-4 justify-center">
              <button
                type="button"
                onClick={() => setSentiment('Positive')}
                className={`flex-1 py-3 px-4 rounded-xl border transition-all duration-200 font-semibold ${
                  sentiment === 'Positive'
                    ? 'bg-emerald-500/20 border-emerald-500 text-emerald-400 ring-1 ring-emerald-500/50'
                    : 'bg-slate-700/50 border-slate-600 text-slate-300 hover:bg-slate-700 hover:border-slate-500'
                }`}
              >
                Positive
              </button>
              <button
                type="button"
                onClick={() => setSentiment('Neutral')}
                className={`flex-1 py-3 px-4 rounded-xl border transition-all duration-200 font-semibold ${
                  sentiment === 'Neutral'
                    ? 'bg-slate-600 border-slate-400 text-white ring-1 ring-slate-400/50'
                    : 'bg-slate-700/50 border-slate-600 text-slate-300 hover:bg-slate-700 hover:border-slate-500'
                }`}
              >
                Neutral
              </button>
              <button
                type="button"
                onClick={() => setSentiment('Negative')}
                className={`flex-1 py-3 px-4 rounded-xl border transition-all duration-200 font-semibold ${
                  sentiment === 'Negative'
                    ? 'bg-red-500/20 border-red-500 text-red-400 ring-1 ring-red-500/50'
                    : 'bg-slate-700/50 border-slate-600 text-slate-300 hover:bg-slate-700 hover:border-slate-500'
                }`}
              >
                Negative
              </button>
            </div>

            <div className="space-y-2">
              <label className="block text-sm font-medium text-slate-300">
                Tell us more (optional)
              </label>
              <textarea
                value={feedbackText}
                onChange={(e) => setFeedbackText(e.target.value)}
                placeholder="Share your thoughts..."
                className="w-full bg-slate-900 border border-slate-700 rounded-xl px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-transparent min-h-[120px] resize-none transition-all"
              ></textarea>
            </div>

            {error && (
              <div className="p-4 bg-red-500/10 border border-red-500/50 rounded-xl flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                <p className="text-sm text-red-400">{error}</p>
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full bg-gradient-to-r from-sky-500 to-indigo-500 hover:from-sky-400 hover:to-indigo-400 text-white font-semibold py-3 px-6 rounded-xl transition-all duration-200 shadow-lg shadow-indigo-500/25 disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center"
            >
              {isSubmitting ? (
                <div className="w-6 h-6 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
              ) : (
                'Submit Feedback'
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
