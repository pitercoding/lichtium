// The news is Brazilian: a fixed time zone keeps the publication day right,
// whatever the time zone of the server.
const formatter = new Intl.DateTimeFormat("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: "America/Sao_Paulo",
});


export function formatDate(value: string): string {
    return formatter.format(new Date(value));
}
