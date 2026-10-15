/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OfferDetailsPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/14 15:56:31 by arouland          #+#    #+#             */
/*   Updated: 2026/10/15 12:51:12 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Link, useParams } from "react-router";
import { useTranslation } from "react-i18next";
import { mockJobOffers } from "../utils/mockJobOffers";

export default function OfferDetailsPage()
{
    const { t } = useTranslation();
    const { offerId } = useParams<{ offerId: string}>();

    const offer = mockJobOffers.find((item) => String(item.id) === offerId,);

    return (
        <section className="flex min-w-0 flex-col gap-6">
            <Link to="/offers" className="self-start rounded text-sm text-accent
                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                    <span aria-hidden="true">← </span>
                    {t("pages.offers")}
            </Link>
            {!offer ? (
                <h1 className="text-2xl font-semibold">
                    {t("offers.notFound")}
                </h1>
            ) : (
                <article className="flex min-w-0 flex-col gap-4">
                    <header className="flex flex-col gap-2">
                        <h1 className="text-2xl font-semibold
                        [overflow-wrap:anywhere] sm:text-[32px]">
                            {offer.title}
                        </h1>
                            
                        <p className="text-muted [overflow-wrap:anywhere]">
                            {offer.company.name}
                        </p>
                    </header>

                    {offer.description && (
                        <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">
                            {offer.description}
                        </p>
                    )}
                </article>
            )}
        </section>
    );
}