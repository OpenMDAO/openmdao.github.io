import { getPermalink, getBlogPermalink, getAsset } from './utils/permalinks';

export const headerData = {
  links: [
    { text: 'Home', href: getPermalink('/') },
    { text: 'Blog', href: getBlogPermalink() },
    {
      text: 'Documentation',
      links: [
        { text: 'OpenMDAO 3.x', href: 'https://openmdao.org/newdocs/' },
        { text: 'Dymos', href: getPermalink('/dymos-documentation/') },
        { text: 'OpenMDAO 2.x Archive', href: getPermalink('/twodocs_list/') },
        { text: 'OpenMDAO 1.x Archive', href: 'https://readthedocs.org/projects/openmdao/' },
        { text: 'OpenMDAO 0.x Archive', href: getPermalink('/archive/') },
      ],
    },
    { text: 'Publications', href: getPermalink('/publications/') },
    { text: 'Stack Overflow', href: 'https://stackoverflow.com/questions/tagged/openmdao', target: '_blank' },
  ],
  actions: [{ text: 'GitHub', href: 'https://github.com/OpenMDAO/OpenMDAO', target: '_blank' }],
};

export const footerData = {
  links: [
    {
      title: 'OpenMDAO',
      links: [
        { text: 'What is OpenMDAO?', href: getPermalink('/what-is-openmdao/') },
        { text: 'Getting started', href: getPermalink('/#getting-started') },
        { text: 'Blog', href: getBlogPermalink() },
        { text: 'Publications', href: getPermalink('/publications/') },
      ],
    },
    {
      title: 'Documentation',
      links: [
        { text: 'OpenMDAO 3.x', href: 'https://openmdao.org/newdocs/' },
        { text: 'Dymos', href: getPermalink('/dymos-documentation/') },
        { text: 'All releases', href: getPermalink('/openmdao_docs/') },
      ],
    },
    {
      title: 'Code',
      links: [
        { text: 'OpenMDAO', href: 'https://github.com/OpenMDAO/OpenMDAO' },
        { text: 'Dymos', href: 'https://github.com/OpenMDAO/dymos' },
        { text: 'pyCycle', href: 'https://github.com/OpenMDAO/pyCycle' },
        { text: 'POEMs', href: 'https://github.com/OpenMDAO/POEMs' },
      ],
    },
    {
      title: 'Community',
      links: [
        { text: 'Stack Overflow', href: 'https://stackoverflow.com/questions/tagged/openmdao' },
        {
          text: 'Workshop videos (YouTube)',
          href: 'https://www.youtube.com/watch?v=5dmyLGy7McM&list=PLPusXFXT29sXIwZfZf3tLs3wr1sPk7d5J',
        },
        { text: 'Report an issue', href: 'https://github.com/OpenMDAO/OpenMDAO/issues' },
      ],
    },
  ],
  secondaryLinks: [{ text: 'Apache 2.0 License', href: 'https://www.apache.org/licenses/LICENSE-2.0' }],
  socialLinks: [
    { ariaLabel: 'RSS', icon: 'tabler:rss', href: getAsset('/rss.xml') },
    { ariaLabel: 'GitHub', icon: 'tabler:brand-github', href: 'https://github.com/OpenMDAO/OpenMDAO' },
  ],
  footNote: `
    OpenMDAO is developed at the <a class="text-blue-600 underline dark:text-muted" href="https://www.nasa.gov/glenn/">NASA Glenn Research Center</a> and released under the Apache 2.0 license.
  `,
};
