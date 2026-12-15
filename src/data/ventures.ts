// The Ventures application form (/ventures/apply).
//
// The site is static, so the form posts each application to our own small
// service (services/ventures-apply, on Azure), which emails it to both
// partners. `endpoint` is that service's address. It is public by nature (it
// is in the page), so it is not a secret. Who receives the mail is set on the
// service, not here.
//
// While `endpoint` is empty the form cannot post: "Send application" opens the
// applicant's own email, addressed to both partners, with the answers in it.
// Do not publish the page in that state.
export const apply = {
    endpoint: 'https://ventures-apply.calmhill-9fc59501.eastus.azurecontainerapps.io/apply',
    // Where an application goes if the post fails: the applicant's own email.
    to: ['hgad@levenhall.com', 'adam@levenhall.com'],
};
