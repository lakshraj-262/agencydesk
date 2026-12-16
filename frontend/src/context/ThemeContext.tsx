import React,{createContext,useContext,useEffect,useState} from 'react';
const C=createContext<{dark:boolean;toggle:()=>void}>({dark:false,toggle:()=>{}});
export function ThemeProvider({children}:{children:React.ReactNode}){const [dark,setDark]=useState(()=>localStorage.getItem('ad_theme')==='dark');useEffect(()=>{document.documentElement.classList.toggle('dark',dark);localStorage.setItem('ad_theme',dark?'dark':'light')},[dark]);return <C.Provider value={{dark,toggle:()=>setDark(v=>!v)}}>{children}</C.Provider>}
export const useTheme=()=>useContext(C);
