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
// resolution: 4K where the original is 4K, 1080p where it is not (only Angleton's). The
// still is the loop's first frame, so the film starts without a jump. Since 13 Dec 2026
// every film runs in its own colour: no tone, filter or blend (Angleton's file is unused).
// One subject per tab, and no aircraft twice: the Capitol, software, a fighter on the
// tanker, a naval drone, soldiers, allied ships, an air drone, a fighter closing.
// Home is one loop: Pennsylvania Avenue at dusk with the dome, the Capitol under cloud, the
// allied formation, an analyst's link chart and an operations screen, then the avenue again.
const C = 'https://commons.wikimedia.org/wiki/File:';
const CAPITOL = 'US Capitol Police. ' + C + 'Join_the_United_States_Capitol_Police_-_Protective_Services_Bureau.webm';
const FORMATION = 'US Air Force. ' + C + 'U_S_Air_Force_B-52s,_F-15_team_up_with_Iraqi_Air_Force_F-16s_in_the_CENTCOM_AOR_(952853).webm';
const F35 = 'US Air Force. ' + C + 'KC-135_supports_regional_operations_through_air_refueling_(1015871).webm';
const RAFALE = 'US Air Force. ' + C + "908th_EARS_refuels_Arm%C3%A9e_de_l'Air_Rafales_(B-Roll).webm";
const W = 'https://www.war.gov/Multimedia/Videos/videoid/';
const SHIPS = 'US 3rd Fleet, RIMPAC 2024, VIRIN 240722-F-IZ285-3002. ' + W + '931424/';
const REAPER = 'US Department of Defense. ' + C + 'MQ-9_Reaper_aerial_video_DOD_107212162-5e1342c0d88af.webm';
const USV = 'US Navy, VIRIN 260701-N-RT381-1001. ' + W + '1015850/';
const CYBER = 'US Army. ' + C + 'Cyber_Control-_2nd_MDTF_Executes_Joint_Information_Warfare_During_Arcane_Thunder_25_(961926).webm';
const ASSAULT = 'US Army. ' + C + 'Swift_Response_25_Air_Assault_Operations_(963493).webm';

export const photos: Record<string, Photo> = {
    home: { file: 'home', uhd: true, source: CAPITOL + ' | ' + FORMATION + ' | ' + CYBER, alt: 'Pennsylvania Avenue at dusk, with the dome of the United States Capitol at its end.' },
    about: { file: 'about', uhd: true, source: CYBER, alt: 'A soldier\u2019s hands at a laptop.' },
    practice: { file: 'practice', uhd: true, source: F35, alt: 'An F-35 taking fuel from a tanker over the sea.' },
    ventures: { file: 'ventures', uhd: true, source: USV, alt: 'Two unmanned naval boats running side by side across calm water.' },
    team: { file: 'team', uhd: true, source: ASSAULT, alt: 'A column of soldiers walking out to a helicopter, seen from behind.' },
    partners: { file: 'partners', uhd: true, source: SHIPS, alt: 'Warships of many navies steaming in formation, with a submarine on the surface ahead of them.' },
    angleton: { file: 'angleton', source: REAPER, alt: 'An unmanned aircraft flying low along a desert ridge.' },
    contact: { file: 'contact', uhd: true, source: RAFALE, alt: 'A fighter closing on a tanker, seen from the tanker.' },
};
