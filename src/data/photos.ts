export interface Photo {
    /** name under /film/: <name>-1080.mp4 is the loop (<name>-720.mp4 for phones), <name>-1280.webp and -1920.webp the frame it starts on */
    file: string;
    /** cut from a 4K original: <name>-2160.mp4 and <name>-3840.webp exist as well */
    uhd?: boolean;
    alt: string;
    /** where the footage came from; a record, not shown on the page */
    source: string;
    /** seconds into the loop that the still shows, when the loop opens on a fade */
    start?: number;
    /** object-position on wide screens, when the centre is not right */
    pos?: string;
    /** object-position on phones, when the centre of the band is not right */
    posPhone?: string;
}

// Every picture is a silent loop cut from a public-domain US government film, from Wikimedia
// Commons or the Department's own public video pages (war.gov), cut at the original's own
// resolution. The still is the loop's first frame, so the film starts without a jump. Every
// film runs in its own colour: no tone, filter or blend (Angleton's file is unused).
// Since 13 Dec 2026 the firm is shown as an intelligence firm first: cities and Washington,
// with military footage only on the market-entry screen (a fighter on the tanker). One
// subject per tab: lower Manhattan from the water, downtown towers, towers and a crane from
// the river, the sun behind a skyline, the Capitol by day. No ships, people or flags
// are used from the New York film, and its shots are cropped clear of legible vessel names.
// Home is one loop: Pennsylvania Avenue at dusk with the dome, a skyline with the sun behind
// it, an analyst's link chart and an operations screen, then the avenue again.
const C = 'https://commons.wikimedia.org/wiki/File:';
const CAPITOL = 'US Capitol Police. ' + C + 'Join_the_United_States_Capitol_Police_-_Protective_Services_Bureau.webm';
const F35 = 'US Air Force. ' + C + 'KC-135_supports_regional_operations_through_air_refueling_(1015871).webm';
const W = 'https://www.war.gov/Multimedia/Videos/videoid/';
const REAPER = 'US Department of Defense. ' + C + 'MQ-9_Reaper_aerial_video_DOD_107212162-5e1342c0d88af.webm';
const NYC = 'US Navy, skyline shots from its film of the 2026 International Naval Review in New York. ' + W + '1018190/';
const CYBER = 'US Army. ' + C + 'Cyber_Control-_2nd_MDTF_Executes_Joint_Information_Warfare_During_Arcane_Thunder_25_(961926).webm';

export const photos: Record<string, Photo> = {
    home: { file: 'home', uhd: true, source: CAPITOL + ' | ' + NYC + ' | ' + CYBER, alt: 'Pennsylvania Avenue at dusk, with the dome of the United States Capitol at its end.' },
    about: { file: 'about', uhd: true, source: NYC, alt: 'Lower Manhattan seen from the water.' },
    practice: { file: 'practice', uhd: true, source: F35, alt: 'An F-35 taking fuel from a tanker over the sea.' },
    ventures: { file: 'ventures', uhd: true, source: NYC, alt: 'Downtown towers seen from the water.' },
    team: { file: 'team', uhd: true, source: CAPITOL, alt: 'The United States Capitol under moving cloud.' },
    partners: { file: 'partners', uhd: true, source: NYC, alt: 'City towers and a construction crane, seen from the river.' },
    angleton: { file: 'angleton', source: REAPER, alt: 'An unmanned aircraft flying low along a desert ridge.' },
    contact: { file: 'contact', uhd: true, source: NYC, alt: 'The sun behind the towers of a city skyline.' },
};
