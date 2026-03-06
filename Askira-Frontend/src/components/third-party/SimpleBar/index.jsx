import { forwardRef } from 'react';
import SimpleBar from 'simplebar-react';
import PropTypes from 'prop-types';

const SimpleBarScroll = forwardRef(({ children, sx, ...other }, ref) => (
  <SimpleBar
    scrollableNodeProps={{ ref }}
    clickOnTrack={false}
    sx={{
      height: 1,
      '& .simplebar-content': {
        height: 1,
        display: 'flex',
        flexDirection: 'column'
      },
      ...sx
    }}
    {...other}
  >
    {children}
  </SimpleBar>
));

SimpleBarScroll.propTypes = {
  children: PropTypes.node,
  sx: PropTypes.object
};

export default SimpleBarScroll;
