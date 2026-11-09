export type OfferPerContract =
{
    contract_type_id: number | null;
    contract_type: string;
    total: number;
};

export type AdminAnalytics = {
    stats: {
        total_users: number;
        pending_job_offers: number;
        total_offers_count: number;
        recent_offers_count: number;
    };
    offer_per_contract_type: OfferPerContract[];
};
