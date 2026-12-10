import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { CheckCircle, XCircle, AlertCircle } from 'lucide-react';

export const EngagementConfirmation = () => {
  const [searchParams] = useSearchParams();
  const status = searchParams.get('status');
  const type = searchParams.get('type');
  
  const [message, setMessage] = useState('');
  const [icon, setIcon] = useState(null);

  useEffect(() => {
    if (status === 'success') {
      if (type === 'interested') {
        setMessage('Thank you! Your interest has been recorded.');
        setIcon(<CheckCircle className="w-16 h-16 text-emerald-500 mb-4" />);
      } else if (type === 'not_interested') {
        setMessage('Thank you. Your preference has been recorded.');
        setIcon(<CheckCircle className="w-16 h-16 text-blue-500 mb-4" />);
      } else {
        setMessage('Thank you! Your response has been recorded.');
        setIcon(<CheckCircle className="w-16 h-16 text-emerald-500 mb-4" />);
      }
    } else if (status === 'invalid') {
      setMessage('Sorry, this engagement link is invalid or has expired.');
      setIcon(<XCircle className="w-16 h-16 text-rose-500 mb-4" />);
    } else {
      setMessage('Processing your response...');
      setIcon(<AlertCircle className="w-16 h-16 text-slate-400 mb-4 animate-pulse" />);
    }
  }, [status, type]);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center justify-center p-4">
      <div className="bg-white p-8 rounded-2xl shadow-sm border border-slate-200 max-w-md w-full text-center">
        <div className="flex justify-center">
          {icon}
        </div>
        <h1 className="text-2xl font-bold text-slate-800 mb-2">Engagement Recorded</h1>
        <p className="text-slate-600 text-lg">
          {message}
        </p>
        
        <div className="mt-8 pt-6 border-t border-slate-100">
          <p className="text-sm text-slate-400">
            You can safely close this window.
          </p>
        </div>
      </div>
    </div>
  );
};
