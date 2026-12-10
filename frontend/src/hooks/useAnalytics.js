import { useQuery } from '@tanstack/react-query';
import { analyticsService } from '../services/analyticsService';

export const useAnalytics = () => {
  const summaryQuery = useQuery({
    queryKey: ['analytics-summary'],
    queryFn: analyticsService.getSummary,
  });

  const channelsQuery = useQuery({
    queryKey: ['analytics-channels'],
    queryFn: analyticsService.getChannels,
  });

  const languagesQuery = useQuery({
    queryKey: ['analytics-languages'],
    queryFn: analyticsService.getLanguages,
  });

  return {
    summary: summaryQuery.data,
    channels: channelsQuery.data || [],
    languages: languagesQuery.data || [],
    isLoading: summaryQuery.isLoading || channelsQuery.isLoading || languagesQuery.isLoading,
  };
};
