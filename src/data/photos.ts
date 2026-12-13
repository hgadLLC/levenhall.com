export interface Photo {
    /** name under /video/<name>.mp4 (the loop) and /images/photo/<name>-1280.webp, -1920.webp (the frame the film starts on);
     *  <name>-m.mp4 and <name>-m.webp are the phone versions, 1280 wide, with the navy tone in the file */
    file: string;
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

// Every picture is a silent loop cut from a US military film on Wikimedia Commons (public
// domain). The still is the loop's first frame, so the film starts without a jump. The navy
// tone is applied in CSS; the files keep their own colour, which the home lens shows.
// One subject per tab, and no aircraft twice: the Capitol, software, a fighter on the
// tanker, a naval drone, soldiers, allied ships, an air drone, a fighter closing.
// Home opens on a cut (home-intro): the Capitol at dawn, the allied formation, an analyst's
// link chart and an operations screen, then rests on the Capitol dome at dawn.
const C = 'https://commons.wikimedia.org/wiki/File:';
const CAPITOL = 'Architect of the Capitol. ' + C + 'United_States_Capitol_Dome_Restoration.webm';
const FORMATION = 'US Air Force. ' + C + 'U_S_Air_Force_B-52s,_F-15_team_up_with_Iraqi_Air_Force_F-16s_in_the_CENTCOM_AOR_(952853).webm';
const F35 = 'US Air Force. ' + C + 'KC-135_supports_regional_operations_through_air_refueling_(1015871).webm';
const RAFALE = 'US Air Force. ' + C + "908th_EARS_refuels_Arm%C3%A9e_de_l'Air_Rafales_(B-Roll).webm";
const SHIPS = 'US Navy. ' + C + 'HMAS_Canberra_(L02)_-_Forty_Ships_and_Submarines_Steam_in_Close_Formation_During_RIMPAC.ogv';
const REAPER = 'US Department of Defense. ' + C + 'MQ-9_Reaper_aerial_video_DOD_107212162-5e1342c0d88af.webm';
const USV = 'US Marine Corps. ' + C + 'Keen_Sword_27_Drone_Demo,_Marine_Corps_Air_Station_Iwakuni,_Japan_2026_(_NO_GRAPHICS_)_(1029137).webm';
const CYBER = 'US Army. ' + C + 'Cyber_Control-_2nd_MDTF_Executes_Joint_Information_Warfare_During_Arcane_Thunder_25_(961926).webm';
const ASSAULT = 'US Army. ' + C + 'Swift_Response_25_Air_Assault_Operations_(963493).webm';

export const photos: Record<string, Photo> = {
    // the opening cut also uses FORMATION and CYBER
    home: { file: 'home', source: CAPITOL + ' | ' + FORMATION + ' | ' + CYBER, alt: 'The United States Capitol at dawn.' },
    about: { file: 'about', source: CYBER, alt: 'A soldier\u2019s hands at a laptop.' },
    practice: { file: 'practice', source: F35, alt: 'An F-35 taking fuel from a tanker over the sea.' },
    ventures: { file: 'ventures', source: USV, alt: 'An unmanned naval boat running at speed across a harbour.' },
    team: { file: 'team', source: ASSAULT, alt: 'A column of soldiers walking out to a helicopter, seen from behind.' },
    partners: { file: 'partners', source: SHIPS, alt: 'Warships of several navies steaming in formation.' },
    angleton: { file: 'angleton', source: REAPER, alt: 'An unmanned aircraft flying low along a desert ridge.' },
    contact: { file: 'contact', source: RAFALE, alt: 'A fighter closing on a tanker, seen from the tanker.' },
};
