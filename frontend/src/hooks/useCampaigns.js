import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { campaignService } from '../services/campaignService';

export const useCampaigns = () => {
  const queryClient = useQueryClient();

  const campaignsQuery = useQuery({
    queryKey: ['campaigns'],
    queryFn: campaignService.getCampaigns,
  });

  const createCampaignMutation = useMutation({
    mutationFn: campaignService.createCampaign,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
      queryClient.invalidateQueries({ queryKey: ['analytics-summary'] });
    },
  });

  const updateCampaignMutation = useMutation({
    mutationFn: ({ id, data }) => campaignService.updateCampaign(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
    },
  });

  const submitForReviewMutation = useMutation({
    mutationFn: ({ id, notes }) => campaignService.submitForReview(id, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
    },
  });

  const sendCampaignMutation = useMutation({
    mutationFn: (id) => campaignService.sendCampaign(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
      queryClient.invalidateQueries({ queryKey: ['analytics-summary'] });
    },
  });

  const approveCampaignMutation = useMutation({
    mutationFn: ({ id, notes }) => campaignService.approveCampaign(id, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
    },
  });

  const rejectCampaignMutation = useMutation({
    mutationFn: ({ id, notes }) => campaignService.rejectCampaign(id, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['campaigns'] });
    },
  });

  return {
    campaigns: campaignsQuery.data || [],
    isLoading: campaignsQuery.isLoading,
    isError: campaignsQuery.isError,
    error: campaignsQuery.error,
    createCampaign: createCampaignMutation.mutateAsync,
    isCreating: createCampaignMutation.isPending,
    updateCampaign: updateCampaignMutation.mutateAsync,
    isUpdating: updateCampaignMutation.isPending,
    submitForReview: submitForReviewMutation.mutateAsync,
    isSubmittingForReview: submitForReviewMutation.isPending,
    sendCampaign: sendCampaignMutation.mutateAsync,
    isSending: sendCampaignMutation.isPending,
    approveCampaign: approveCampaignMutation.mutateAsync,
    isApproving: approveCampaignMutation.isPending,
    rejectCampaign: rejectCampaignMutation.mutateAsync,
    isRejecting: rejectCampaignMutation.isPending,
  };
};
