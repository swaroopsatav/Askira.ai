import React from 'react';

const Sidebar = ({ sections, activeSection, onSectionChange }) => (
  <nav style={{
    width: 220,
    background: '#f5f5f5',
    height: '100vh',
    borderRight: '1px solid #e0e0e0',
    padding: '32px 0'
  }}>
    <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
      {sections.map(sec => (
        <li key={sec.id}>
          <button
            style={{
              width: '100%',
              padding: '14px 30px',
              textAlign: 'left',
              background: activeSection === sec.id ? '#e3eaff' : 'transparent',
              border: 'none',
              fontWeight: activeSection === sec.id ? 600 : 400,
              color: '#222',
              cursor: 'pointer'
            }}
            onClick={() => onSectionChange(sec.id)}
          >
            {sec.icon && <span style={{ marginRight: 10 }}>{sec.icon}</span>}
            {sec.label}
          </button>
        </li>
      ))}
    </ul>
  </nav>
);

export default Sidebar;