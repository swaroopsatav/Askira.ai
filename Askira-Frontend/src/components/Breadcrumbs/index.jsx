import React from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumb as MuiBreadcrumb, Box } from '@mui/material';

const Breadcrumbs = ({ navigation, title }) => {
  return (
    <Box mb={2}>
      <MuiBreadcrumb aria-label="breadcrumb">
        <Link to="/" style={{ textDecoration: 'none', color: 'inherit' }}>
          Home
        </Link>
        {navigation?.map((item, index) => (
          <Link
            key={index}
            to={item.url}
            style={{
              textDecoration: 'none',
              color: 'inherit',
              marginLeft: '8px'
            }}
          >
            / {item.title}
          </Link>
        ))}
      </MuiBreadcrumb>
      {title && <h3>{title}</h3>}
    </Box>
  );
};

export default Breadcrumbs;
