import React from 'react';

export const HeaderRefreshContext = React.createContext(() => {});

export function useHeaderRefresh() {
  return React.useContext(HeaderRefreshContext);
}
