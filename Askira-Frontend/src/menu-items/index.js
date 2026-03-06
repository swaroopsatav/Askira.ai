const menuItems = {
  items: [{
    id: 'dashboard',
    title: 'Dashboard',
    type: 'group',
    children: [
      {
        id: 'default',
        title: 'Default',
        type: 'item',
        url: '/',
        icon: 'dashboard',
        breadcrumbs: false
      }
    ]
  }]
};

export default menuItems;
