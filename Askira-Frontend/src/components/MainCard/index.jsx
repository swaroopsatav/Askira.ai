import { Box } from '@mui/material';
import PropTypes from 'prop-types';

const MainCard = ({ children, sx = {}, ...others }) => {
  return (
    <Box
      sx={{
        position: 'relative',
        borderRadius: 2,
        border: '1px solid',
        borderColor: 'divider',
        ...sx
      }}
      {...others}
    >
      {children}
    </Box>
  );
};

MainCard.propTypes = {
  children: PropTypes.node,
  sx: PropTypes.object
};

export default MainCard;
