export interface Service {
    id: string;
    title: string;
    /** the name as it fits one line of the strip */
    short: string;
    /** two lines at most in the five-cell strip */
    brief: string;
    line: string;
}

// One line each. The page is one screen: what we do, not how long it takes.
export const services: Service[] = [
    { id: 'market-intelligence', title: 'Market Intelligence', short: 'Market Intelligence', line: 'Sourced, assessed intelligence on defense, government and dual-use markets.', brief: 'Sourced intelligence on defense and dual-use markets.' },
    { id: 'advisory', title: 'Market Entry Advisory', short: 'Market Entry', line: 'Who buys, how they buy, and what stands between you and a contract.', brief: 'Who buys, how they buy, and what stands in the way.' },
    { id: 'rapid-procurement', title: 'Rapid Procurement Pathways', short: 'Rapid Procurement', line: 'CSOs, OTAs and follow-on production, for the firms they fit.', brief: 'CSO and OTA routes, for the firms they fit.' },
    { id: 'executive-placement', title: 'Executive Placement', short: 'Executive Placement', line: 'US defense executives to lead your American operations.', brief: 'US defense executives to lead your American team.' },
    { id: 'tax-services', title: 'International Tax Services', short: 'Tax Structuring', line: 'Cross-border structuring, with our partner CST Tax.', brief: 'Cross-border structuring, with our partner CST Tax.' },
];
