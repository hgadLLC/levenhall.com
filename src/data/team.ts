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
    /** the dialog: the bio in full, one string to a paragraph; the first is set as the lead. It is prose and it wraps.
     *  Every statement comes from the person's own bio; nothing is added that they have not said. */
    profile: string[];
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
            'Adam Leslie leads Levenhall as Chairman and CEO. His career runs through sovereign intelligence service, diplomatic engagement and military aviation, then executive leadership of a nonprofit and the architecture of US government markets.',
            'He operates in the upper tier of independent national security strategists in Washington, DC. Clients retain him in high-consequence situations for three things: judgment, structural insight and disciplined execution.',
            'At Levenhall he sets the firm’s direction and counsels executives and boards on national security strategy, entry into the US government market, and the contract structures that make an entry hold.',
        ],
        expertise: [
            'National security & geopolitical strategy',
            'Defense sector positioning & sovereign risk assessment',
            'US government market entry & contract architecture',
            'CSO, OTA & rapid procurement pathways',
            'Executive & board-level strategic counsel',
            'Sensitive opportunity structuring & cross-border strategy',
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
            'Hassan Gad directs business transformation at Levenhall. He leads the firm’s AI adoption strategy, federal business development and market intelligence, and he leads the build of Griffin, its flagship product.',
            'His work covers three areas: the design and deployment of private AI infrastructure for government and enterprise clients, competitive intelligence for federal procurement, and cross-border venture strategy between the United States and the Middle East and North Africa.',
            'Based in Washington, DC, he takes non-traditional and international companies into the US government market. He pairs an operator’s instinct with the technical fluency to turn a complex government opportunity into a strategy a company can execute.',
        ],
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
            'Dr Nishank Motwani is Levenhall’s Vice President of Technology, Industry, and Strategy. He advises executive leadership on global security, emerging technology and geopolitical risk.',
            'His career spans the Quad nations and includes significant experience in Afghanistan and the Middle East. He turns geostrategic shifts into intelligence that leaders can act on, working where national security policy, commercial markets and contested spaces meet.',
            'He advises on AUKUS-related defense integration, on countering adversarial grey zone activity, and on the social and political effects of disruptive technologies. His work protects clients’ interests and finds their openings across the Indo-Pacific, the Middle East and the United States.',
        ],
        expertise: [
            'Geostrategy & national security',
            'Applied defense frameworks (AUKUS/Quad/NATO)',
            'Critical tech policy & strategic foresight',
            'Net assessments & competitive intelligence',
            'Global defense market access & positioning',
            'Grey zone analytics & hybrid threat strategy',
        ],
    },
];
