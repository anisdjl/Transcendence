export async function getPendingOffers()
{
  const response = await fetch("/api/offers-admin?page=1&page_size=10",{ credentials: "same-origin" });
  if (!response.ok)
    throw new Error("${response.status}");
  const data = await response.json();
  return data;
}