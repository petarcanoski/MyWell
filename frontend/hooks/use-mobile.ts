import { useEffect, useState } from "react";

export function useMobile(breakpoint = 768) {
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const mediaQuery = window.matchMedia(`(max-width: ${breakpoint}px)`);
    const updateState = () => setIsMobile(mediaQuery.matches);

    updateState();
    mediaQuery.addEventListener("change", updateState);

    return () => mediaQuery.removeEventListener("change", updateState);
  }, [breakpoint]);

  return isMobile;
}

