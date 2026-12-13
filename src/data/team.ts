export interface TeamMember {
    /** used in the dialog's id and its opener: bio-adam */
    id: string;
    first: string;
    name: string;
    title: string;
    /** the title where one line is short: the team strip, and the dialog on a phone */
    short: string;
    photo: string;
    linkedin: string;
    email: string;
    phone: string;
    /** the dialog. Every sentence is one line on a phone: keep each under about 45 characters. */
    profile: string[];
    list: { label: string; items: string[] };
    expertise: string[];
}

export const team: TeamMember[] = [
    {
        id: 'adam',
        first: 'Adam',
        name: 'Adam J.P. Leslie',
        title: 'Chairman & CEO',
        short: 'Chairman & CEO',
        photo: '/images/team/adam-leslie.jpg',
        linkedin: 'https://www.linkedin.com/in/adamjpleslie/',
        email: 'adam@levenhall.com',
        phone: '+1 (202) 568-2101',
        profile: [
            'Adam Leslie is a national security strategist.',
            'He practices independently in Washington, DC.',
            'Clients retain him for high-consequence work.',
            'He brings judgment and disciplined execution.',
        ],
        list: {
            label: 'Career',
            items: [
                'Sovereign intelligence service',
                'Diplomatic engagement',
                'Military aviation',
                'Executive nonprofit leadership',
                'US government market architecture',
            ],
        },
        expertise: [
            'National security & geopolitical strategy',
            'Defense positioning & sovereign risk',
            'US market entry & contract architecture',
            'CSO, OTA & rapid procurement pathways',
            'Executive & board-level strategic counsel',
            'Sensitive cross-border opportunities',
        ],
    },
    {
        id: 'hassan',
        first: 'Hassan',
        name: 'Hassan Gad',
        title: 'Director of Business Transformation',
        short: 'Director, Business Transformation',
        photo: '/images/team/hassan-gad.jpg',
        linkedin: 'https://www.linkedin.com/in/hassangad/',
        email: 'hgad@levenhall.com',
        phone: '',
        profile: [
            'Hassan Gad leads business transformation.',
            'He is based in Washington, DC.',
            'He guides new entrants into the US market.',
            'He turns federal opportunities into strategy.',
        ],
        list: {
            label: 'Leads',
            items: [
                'AI adoption strategy',
                'Federal business development',
                'Market intelligence',
            ],
        },
        expertise: [
            'AI strategy & enterprise transformation',
            'Federal market entry & business development',
            'Private AI infrastructure & deployment',
            'Competitive intelligence & market analysis',
            'US-MENA cross-border strategy',
            'Venture capital & emerging technology',
        ],
    },
    {
        id: 'nishank',
        first: 'Nishank',
        name: 'Nishank Motwani, PhD',
        title: 'Vice President of Technology, Industry, and Strategy',
        short: 'VP, Technology, Industry & Strategy',
        photo: '/images/team/nishank-motwani.jpg',
        linkedin: 'https://www.linkedin.com/in/nishankmotwani/',
        email: 'nmotwani@levenhall.com',
        phone: '',
        profile: [
            'Dr Nishank Motwani is a strategic advisor.',
            'He advises executives on geopolitical risk.',
            'He turns geostrategic shifts into intelligence.',
            'He works where security and markets meet.',
        ],
        list: {
            label: 'Regions',
            items: [
                'The Quad nations',
                'Afghanistan',
                'The Middle East',
                'The Indo-Pacific',
            ],
        },
        expertise: [
            'Geostrategy & national security',
            'Defense frameworks: AUKUS, Quad, NATO',
            'Critical tech policy & strategic foresight',
            'Net assessments & competitive intelligence',
            'Global defense market access & positioning',
            'Grey zone analytics & hybrid threat strategy',
        ],
    },
];
