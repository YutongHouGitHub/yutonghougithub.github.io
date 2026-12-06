// Keep links from the former single-page homepage working.
const destinations = new Map([
    ['education', 'education.html'],
    ['awards', 'education.html#awards'],
    ['research', 'research.html'],
    ['experience', 'research.html#experience'],
    ['publications', 'research.html#publications']
]);
const destination = destinations.get(location.hash.slice(1));
if (destination) location.replace(destination);
