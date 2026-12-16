import { getPermalink } from './utils/permalinks';

export const headerData = {
  links: [
    { text: 'Home', href: getPermalink('/') },
    { text: 'Documentation', href: getPermalink('/documentation/') },
    { text: 'Publications', href: getPermalink('/publications/') },
    { text: 'Discussions', href: 'https://github.com/OpenMDAO/OpenMDAO/discussions', target: '_blank' },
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
        { text: 'Publications', href: getPermalink('/publications/') },
      ],
    },
    {
      title: 'Documentation',
      columns: 2,
      links: [
        { text: 'OpenMDAO', href: 'https://openmdao.github.io/OpenMDAO' },
        { text: 'Dymos', href: 'https://openmdao.github.io/dymos/' },
        { text: 'Aviary', href: 'https://openmdao.github.io/Aviary/' },
        { text: 'MPhys', href: 'https://openmdao.github.io/mphys/' },
        { text: 'UQPCE', href: 'https://nasa.github.io/UQPCE/' },
        { text: 'Archived', href: '/documentation/#archived-documentation' },
      ],
    },
    {
      title: 'Code',
      columns: 2,
      links: [
        { text: 'OpenMDAO', href: 'https://github.com/OpenMDAO/OpenMDAO' },
        { text: 'Dymos', href: 'https://github.com/OpenMDAO/dymos' },
        { text: 'pyCycle', href: 'https://github.com/OpenMDAO/pyCycle' },
        { text: 'Aviary', href: 'https://github.com/OpenMDAO/Aviary' },
        { text: 'MPhys', href: 'https://github.com/OpenMDAO/mphys' },
        { text: 'UQPCE', href: 'https://github.com/nasa/UQPCE' },
      ],
    },
    {
      title: 'Community',
      links: [
        { text: 'Discussions', href: 'https://github.com/OpenMDAO/OpenMDAO/discussions' },
        {
          text: 'OpenMDAO videos (YouTube)',
          href: 'https://www.youtube.com/user/OpenMDAO',
        },
        { text: 'Report an issue', href: 'https://github.com/OpenMDAO/OpenMDAO/issues' },
      ],
    },
  ],
  secondaryLinks: [{ text: 'Apache 2.0 License', href: 'https://www.apache.org/licenses/LICENSE-2.0' }],
  socialLinks: [{ ariaLabel: 'GitHub', icon: 'tabler:brand-github', href: 'https://github.com/OpenMDAO/OpenMDAO' }],
  footNote: `
    OpenMDAO is released under the Apache 2.0 license.
  `,
};
