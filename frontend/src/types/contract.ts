export type OfferPerContract =
{
    contract_type_id: number | null;
    contract_type: string;
    total: number;
};

type RankedOffer = {
    id: number;
    title: string;
    company_name: string;
    url_logo: string | null;
    contract_type: string | null;
};

type RankedCompany = {
    id: number;
    name: string;
    url_website: string | null;
    url_logo: string | null;
    offer_count: number;
};

export type AnalyticsRankings = {
    viewed_offers: (RankedOffer & { viewers: number })[];
    saved_offers: (RankedOffer & { saves: number })[];
    companies: RankedCompany[];
};

export type AdminAnalytics = {
    stats: {
        total_users: number;
        pending_job_offers: number;
        total_offers_count: number;
        recent_offers_count: number;
    };
    offer_per_contract_type: OfferPerContract[];
    rankings: AnalyticsRankings;
};
