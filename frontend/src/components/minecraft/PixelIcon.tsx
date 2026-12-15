import React from 'react';

export type PixelIconName =
  | 'grass'
  | 'creeper'
  | 'speech'
  | 'player'
  | 'chestplate'
  | 'pose'
  | 'mic'
  | 'clock'
  | 'redstone-link'
  | 'computer'
  | 'chest'
  | 'villager'
  | 'paper-emerald'
  | 'bookshelf'
  | 'repeater'
  | 'written-book'
  | 'enchanted-book'
  | 'gear'
  | 'disc'
  | 'envelope'
  | 'calendar'
  | 'drive'
  | 'speaker'
  | 'camera'
  | 'minimize'
  | 'maximize'
  | 'close'
  | 'check'
  | 'warning'
  | 'arrow-left'
  | 'arrow-right'
  | 'search'
  | 'plus'
  | 'trash'
  | 'save'
  | 'play'
  | 'pause'
  | 'skip'
  | 'refresh'
  | 'lock'
  | 'unlock'
  | 'emerald'
  | 'diamond'
  | 'gold'
  | 'redstone'
  | 'info';

interface PixelIconProps {
  name: PixelIconName;
  size?: number;
  className?: string;
}

export const PixelIcon: React.FC<PixelIconProps> = ({
  name,
  size = 20,
  className = '',
}) => {
  const renderArt = () => {
    switch (name) {
      case 'grass':
        return (
          <>
            <rect x="1" y="1" width="14" height="14" fill="#141917" />
            <rect x="2" y="2" width="12" height="4" fill="#539C24" />
            <rect x="2" y="2" width="12" height="1" fill="#92E72C" />
            <rect x="3" y="6" width="2" height="1" fill="#539C24" />
            <rect x="8" y="6" width="3" height="1" fill="#539C24" />
            <rect x="12" y="6" width="2" height="1" fill="#328C08" />
            <rect x="2" y="6" width="12" height="8" fill="#805332" />
            <rect x="3" y="7" width="10" height="7" fill="#6B4427" />
            <rect x="4" y="9" width="2" height="2" fill="#805332" />
            <rect x="10" y="10" width="2" height="2" fill="#9A6740" />
            <rect x="6" y="12" width="2" height="1" fill="#54331B" />
          </>
        );

      case 'creeper':
        return (
          <>
            <rect x="1" y="1" width="14" height="14" fill="#141917" />
            <rect x="2" y="2" width="12" height="12" fill="#539C24" />
            <rect x="2" y="2" width="12" height="2" fill="#92E72C" />
            <rect x="4" y="4" width="3" height="3" fill="#141917" />
            <rect x="9" y="4" width="3" height="3" fill="#141917" />
            <rect x="7" y="7" width="2" height="2" fill="#141917" />
            <rect x="5" y="9" width="6" height="3" fill="#141917" />
            <rect x="5" y="12" width="2" height="2" fill="#141917" />
            <rect x="9" y="12" width="2" height="2" fill="#141917" />
          </>
        );

      case 'speech':
        return (
          <>
            <rect x="2" y="2" width="12" height="9" fill="#141917" />
            <rect x="3" y="3" width="10" height="7" fill="#F5F5F5" />
            <rect x="4" y="11" width="3" height="2" fill="#141917" />
            <rect x="4" y="10" width="2" height="2" fill="#F5F5F5" />
            <rect x="5" y="6" width="1" height="1" fill="#328C08" />
            <rect x="7" y="6" width="2" height="1" fill="#328C08" />
            <rect x="10" y="6" width="1" height="1" fill="#328C08" />
          </>
        );

      case 'player':
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#141917" />
            <rect x="3" y="3" width="10" height="10" fill="#FFCD94" />
            <rect x="3" y="3" width="10" height="3" fill="#4A2B18" />
            <rect x="3" y="6" width="2" height="2" fill="#4A2B18" />
            <rect x="11" y="6" width="2" height="2" fill="#4A2B18" />
            <rect x="4" y="8" width="2" height="2" fill="#00CDE8" />
            <rect x="10" y="8" width="2" height="2" fill="#00CDE8" />
            <rect x="6" y="11" width="4" height="1" fill="#A16B4A" />
            {/* Cyan headset band */}
            <rect x="2" y="6" width="1" height="4" fill="#00CDE8" />
            <rect x="13" y="6" width="1" height="4" fill="#00CDE8" />
          </>
        );

      case 'chestplate':
        return (
          <>
            <rect x="2" y="2" width="4" height="3" fill="#141917" />
            <rect x="10" y="2" width="4" height="3" fill="#141917" />
            <rect x="1" y="4" width="14" height="10" fill="#141917" />
            <rect x="2" y="3" width="3" height="4" fill="#00CDE8" />
            <rect x="11" y="3" width="3" height="4" fill="#00CDE8" />
            <rect x="4" y="5" width="8" height="8" fill="#00CDE8" />
            <rect x="5" y="6" width="6" height="2" fill="#90F4FF" />
            <rect x="6" y="8" width="4" height="4" fill="#009BB0" />
          </>
        );

      case 'pose':
        return (
          <>
            <rect x="6" y="1" width="4" height="4" fill="#FFCD94" />
            <rect x="6" y="1" width="4" height="1" fill="#4A2B18" />
            <rect x="5" y="5" width="6" height="5" fill="#1E2422" />
            <rect x="7" y="6" width="2" height="3" fill="#00CDE8" />
            <rect x="3" y="5" width="2" height="4" fill="#539C24" />
            <rect x="11" y="4" width="2" height="4" fill="#539C24" />
            <rect x="5" y="10" width="2" height="5" fill="#141917" />
            <rect x="9" y="10" width="3" height="4" fill="#141917" />
          </>
        );

      case 'mic':
        return (
          <>
            <rect x="5" y="1" width="6" height="8" fill="#141917" />
            <rect x="6" y="2" width="4" height="6" fill="#00CDE8" />
            <rect x="7" y="3" width="2" height="2" fill="#90F4FF" />
            <rect x="4" y="7" width="1" height="3" fill="#C6C6C6" />
            <rect x="11" y="7" width="1" height="3" fill="#C6C6C6" />
            <rect x="5" y="10" width="6" height="1" fill="#C6C6C6" />
            <rect x="7" y="11" width="2" height="3" fill="#C6C6C6" />
            <rect x="5" y="14" width="6" height="1" fill="#686868" />
          </>
        );

      case 'clock':
        return (
          <>
            <rect x="3" y="2" width="10" height="12" fill="#141917" />
            <rect x="2" y="3" width="12" height="10" fill="#141917" />
            <rect x="4" y="3" width="8" height="10" fill="#EBC33F" />
            <rect x="3" y="4" width="10" height="8" fill="#EBC33F" />
            <rect x="5" y="5" width="6" height="6" fill="#252B29" />
            <rect x="7" y="5" width="2" height="4" fill="#F5F5F5" />
            <rect x="8" y="8" width="3" height="1" fill="#00CDE8" />
          </>
        );

      case 'redstone-link':
        return (
          <>
            <rect x="2" y="5" width="5" height="6" fill="#141917" />
            <rect x="9" y="5" width="5" height="6" fill="#141917" />
            <rect x="3" y="6" width="3" height="4" fill="#D82C26" />
            <rect x="10" y="6" width="3" height="4" fill="#D82C26" />
            <rect x="5" y="7" width="6" height="2" fill="#FF6B66" />
          </>
        );

      case 'computer':
        return (
          <>
            <rect x="1" y="2" width="14" height="10" fill="#141917" />
            <rect x="2" y="3" width="12" height="8" fill="#686868" />
            <rect x="3" y="4" width="10" height="6" fill="#193516" />
            <rect x="4" y="5" width="4" height="1" fill="#92E72C" />
            <rect x="4" y="7" width="6" height="1" fill="#00CDE8" />
            <rect x="6" y="12" width="4" height="2" fill="#686868" />
            <rect x="4" y="14" width="8" height="1" fill="#141917" />
          </>
        );

      case 'chest':
        return (
          <>
            <rect x="1" y="2" width="14" height="12" fill="#141917" />
            <rect x="2" y="3" width="12" height="4" fill="#B18A50" />
            <rect x="2" y="7" width="12" height="1" fill="#141917" />
            <rect x="2" y="8" width="12" height="5" fill="#805332" />
            <rect x="7" y="6" width="2" height="3" fill="#EBC33F" />
          </>
        );

      case 'villager':
        return (
          <>
            <rect x="3" y="1" width="10" height="14" fill="#141917" />
            <rect x="4" y="2" width="8" height="12" fill="#C7966F" />
            <rect x="4" y="5" width="8" height="1" fill="#4A2B18" />
            <rect x="5" y="6" width="2" height="2" fill="#27C95B" />
            <rect x="9" y="6" width="2" height="2" fill="#27C95B" />
            <rect x="7" y="7" width="2" height="5" fill="#A67652" />
            <rect x="5" y="12" width="6" height="1" fill="#734C32" />
          </>
        );

      case 'paper-emerald':
        return (
          <>
            <rect x="2" y="1" width="9" height="13" fill="#141917" />
            <rect x="3" y="2" width="7" height="11" fill="#F5F5F5" />
            <rect x="4" y="4" width="5" height="1" fill="#686868" />
            <rect x="4" y="6" width="5" height="1" fill="#686868" />
            <rect x="4" y="8" width="3" height="1" fill="#686868" />
            <rect x="9" y="7" width="6" height="8" fill="#141917" />
            <rect x="10" y="8" width="4" height="6" fill="#27C95B" />
            <rect x="11" y="9" width="2" height="2" fill="#92E72C" />
          </>
        );

      case 'bookshelf':
        return (
          <>
            <rect x="1" y="1" width="14" height="14" fill="#141917" />
            <rect x="2" y="2" width="12" height="12" fill="#B18A50" />
            <rect x="3" y="3" width="10" height="4" fill="#252B29" />
            <rect x="3" y="9" width="10" height="4" fill="#252B29" />
            <rect x="4" y="3" width="2" height="4" fill="#D82C26" />
            <rect x="7" y="3" width="2" height="4" fill="#00CDE8" />
            <rect x="10" y="3" width="2" height="4" fill="#539C24" />
            <rect x="4" y="9" width="2" height="4" fill="#EBC33F" />
            <rect x="7" y="9" width="3" height="4" fill="#805332" />
            <rect x="11" y="9" width="2" height="4" fill="#27C95B" />
          </>
        );

      case 'repeater':
        return (
          <>
            <rect x="1" y="2" width="14" height="12" fill="#141917" />
            <rect x="2" y="3" width="12" height="10" fill="#686868" />
            <rect x="4" y="7" width="8" height="2" fill="#D82C26" />
            <rect x="4" y="4" width="2" height="4" fill="#FF5555" />
            <rect x="10" y="4" width="2" height="4" fill="#FF5555" />
          </>
        );

      case 'written-book':
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#141917" />
            <rect x="3" y="3" width="10" height="10" fill="#805332" />
            <rect x="4" y="4" width="8" height="8" fill="#B18A50" />
            <rect x="3" y="3" width="2" height="10" fill="#54331B" />
            <rect x="7" y="5" width="4" height="1" fill="#F5F5F5" />
            <rect x="7" y="7" width="4" height="1" fill="#F5F5F5" />
          </>
        );

      case 'enchanted-book':
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#141917" />
            <rect x="3" y="3" width="10" height="10" fill="#4E2A84" />
            <rect x="4" y="4" width="8" height="8" fill="#7E42D6" />
            <rect x="3" y="3" width="2" height="10" fill="#2F1854" />
            <rect x="6" y="7" width="5" height="2" fill="#00CDE8" />
            <rect x="8" y="5" width="1" height="6" fill="#EBC33F" />
          </>
        );

      case 'gear':
        return (
          <>
            <rect x="6" y="1" width="4" height="14" fill="#686868" />
            <rect x="1" y="6" width="14" height="4" fill="#686868" />
            <rect x="3" y="3" width="10" height="10" fill="#C6C6C6" />
            <rect x="6" y="6" width="4" height="4" fill="#252B29" />
          </>
        );

      case 'disc':
        return (
          <>
            <rect x="3" y="2" width="10" height="12" fill="#141917" />
            <rect x="2" y="3" width="12" height="10" fill="#141917" />
            <rect x="4" y="3" width="8" height="10" fill="#252B29" />
            <rect x="3" y="4" width="10" height="8" fill="#252B29" />
            <rect x="6" y="6" width="4" height="4" fill="#27C95B" />
            <rect x="7" y="7" width="2" height="2" fill="#141917" />
          </>
        );

      case 'envelope':
        return (
          <>
            <rect x="1" y="3" width="14" height="10" fill="#141917" />
            <rect x="2" y="4" width="12" height="8" fill="#F5F5F5" />
            <rect x="3" y="5" width="2" height="2" fill="#D82C26" />
            <rect x="11" y="5" width="2" height="2" fill="#D82C26" />
            <rect x="5" y="7" width="6" height="2" fill="#D82C26" />
          </>
        );

      case 'calendar':
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#141917" />
            <rect x="3" y="3" width="10" height="3" fill="#D82C26" />
            <rect x="3" y="6" width="10" height="7" fill="#F5F5F5" />
            <rect x="5" y="8" width="2" height="2" fill="#328C08" />
            <rect x="9" y="8" width="2" height="2" fill="#252B29" />
          </>
        );

      case 'drive':
        return (
          <>
            <rect x="2" y="4" width="12" height="9" fill="#141917" />
            <rect x="3" y="2" width="5" height="2" fill="#EBC33F" />
            <rect x="3" y="5" width="10" height="7" fill="#00CDE8" />
            <rect x="5" y="7" width="6" height="3" fill="#539C24" />
          </>
        );

      case 'speaker':
        return (
          <>
            <rect x="2" y="5" width="4" height="6" fill="#C6C6C6" />
            <rect x="6" y="3" width="3" height="10" fill="#C6C6C6" />
            <rect x="11" y="5" width="2" height="6" fill="#00CDE8" />
            <rect x="13" y="3" width="2" height="10" fill="#00CDE8" />
          </>
        );

      case 'camera':
        return (
          <>
            <rect x="1" y="4" width="14" height="9" fill="#141917" />
            <rect x="5" y="2" width="6" height="2" fill="#686868" />
            <rect x="2" y="5" width="12" height="7" fill="#686868" />
            <rect x="6" y="6" width="4" height="4" fill="#00CDE8" />
          </>
        );

      case 'minimize':
        return <rect x="3" y="11" width="10" height="2" fill="#F5F5F5" />;

      case 'maximize':
        return (
          <>
            <rect x="3" y="3" width="10" height="10" fill="#F5F5F5" />
            <rect x="5" y="5" width="6" height="6" fill="#252B29" />
          </>
        );

      case 'close':
        return (
          <>
            <rect x="3" y="3" width="2" height="2" fill="#F5F5F5" />
            <rect x="5" y="5" width="2" height="2" fill="#F5F5F5" />
            <rect x="7" y="7" width="2" height="2" fill="#F5F5F5" />
            <rect x="9" y="5" width="2" height="2" fill="#F5F5F5" />
            <rect x="11" y="3" width="2" height="2" fill="#F5F5F5" />
            <rect x="9" y="9" width="2" height="2" fill="#F5F5F5" />
            <rect x="11" y="11" width="2" height="2" fill="#F5F5F5" />
            <rect x="5" y="9" width="2" height="2" fill="#F5F5F5" />
            <rect x="3" y="11" width="2" height="2" fill="#F5F5F5" />
          </>
        );

      case 'check':
        return (
          <>
            <rect x="2" y="8" width="2" height="2" fill="#92E72C" />
            <rect x="4" y="10" width="2" height="2" fill="#92E72C" />
            <rect x="6" y="12" width="2" height="2" fill="#92E72C" />
            <rect x="8" y="10" width="2" height="2" fill="#92E72C" />
            <rect x="10" y="7" width="2" height="3" fill="#92E72C" />
            <rect x="12" y="4" width="2" height="3" fill="#92E72C" />
          </>
        );

      case 'warning':
        return (
          <>
            <rect x="6" y="2" width="4" height="3" fill="#EBC33F" />
            <rect x="4" y="5" width="8" height="4" fill="#EBC33F" />
            <rect x="2" y="9" width="12" height="5" fill="#EBC33F" />
            <rect x="7" y="5" width="2" height="4" fill="#141917" />
            <rect x="7" y="11" width="2" height="2" fill="#141917" />
          </>
        );

      case 'arrow-left':
        return (
          <>
            <rect x="4" y="7" width="8" height="2" fill="#F5F5F5" />
            <rect x="6" y="5" width="2" height="2" fill="#F5F5F5" />
            <rect x="6" y="9" width="2" height="2" fill="#F5F5F5" />
            <rect x="8" y="3" width="2" height="2" fill="#F5F5F5" />
            <rect x="8" y="11" width="2" height="2" fill="#F5F5F5" />
          </>
        );

      case 'arrow-right':
        return (
          <>
            <rect x="4" y="7" width="8" height="2" fill="#F5F5F5" />
            <rect x="8" y="5" width="2" height="2" fill="#F5F5F5" />
            <rect x="8" y="9" width="2" height="2" fill="#F5F5F5" />
            <rect x="6" y="3" width="2" height="2" fill="#F5F5F5" />
            <rect x="6" y="11" width="2" height="2" fill="#F5F5F5" />
          </>
        );

      case 'search':
        return (
          <>
            <rect x="3" y="2" width="6" height="2" fill="#00CDE8" />
            <rect x="2" y="4" width="2" height="4" fill="#00CDE8" />
            <rect x="8" y="4" width="2" height="4" fill="#00CDE8" />
            <rect x="3" y="8" width="6" height="2" fill="#00CDE8" />
            <rect x="9" y="9" width="2" height="2" fill="#B18A50" />
            <rect x="11" y="11" width="3" height="3" fill="#805332" />
          </>
        );

      case 'plus':
        return (
          <>
            <rect x="7" y="3" width="2" height="10" fill="#92E72C" />
            <rect x="3" y="7" width="10" height="2" fill="#92E72C" />
          </>
        );

      case 'trash':
        return (
          <>
            <rect x="4" y="2" width="8" height="2" fill="#C6C6C6" />
            <rect x="3" y="5" width="10" height="9" fill="#D82C26" />
            <rect x="5" y="7" width="2" height="5" fill="#141917" />
            <rect x="9" y="7" width="2" height="5" fill="#141917" />
          </>
        );

      case 'save':
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#00CDE8" />
            <rect x="4" y="2" width="7" height="4" fill="#F5F5F5" />
            <rect x="4" y="8" width="8" height="5" fill="#141917" />
          </>
        );

      case 'play':
        return (
          <>
            <rect x="4" y="3" width="2" height="10" fill="#92E72C" />
            <rect x="6" y="4" width="2" height="8" fill="#92E72C" />
            <rect x="8" y="5" width="2" height="6" fill="#92E72C" />
            <rect x="10" y="7" width="2" height="2" fill="#92E72C" />
          </>
        );

      case 'pause':
        return (
          <>
            <rect x="4" y="3" width="3" height="10" fill="#EBC33F" />
            <rect x="9" y="3" width="3" height="10" fill="#EBC33F" />
          </>
        );

      case 'skip':
        return (
          <>
            <rect x="3" y="4" width="2" height="8" fill="#F5F5F5" />
            <rect x="5" y="5" width="2" height="6" fill="#F5F5F5" />
            <rect x="7" y="7" width="2" height="2" fill="#F5F5F5" />
            <rect x="11" y="4" width="2" height="8" fill="#F5F5F5" />
          </>
        );

      case 'refresh':
        return (
          <>
            <rect x="4" y="3" width="8" height="2" fill="#92E72C" />
            <rect x="3" y="5" width="2" height="4" fill="#92E72C" />
            <rect x="4" y="11" width="8" height="2" fill="#92E72C" />
            <rect x="11" y="7" width="2" height="4" fill="#92E72C" />
          </>
        );

      case 'lock':
        return (
          <>
            <rect x="5" y="2" width="6" height="2" fill="#C6C6C6" />
            <rect x="4" y="4" width="2" height="3" fill="#C6C6C6" />
            <rect x="10" y="4" width="2" height="3" fill="#C6C6C6" />
            <rect x="3" y="7" width="10" height="7" fill="#EBC33F" />
            <rect x="7" y="9" width="2" height="3" fill="#141917" />
          </>
        );

      case 'unlock':
        return (
          <>
            <rect x="7" y="2" width="6" height="2" fill="#C6C6C6" />
            <rect x="11" y="4" width="2" height="3" fill="#C6C6C6" />
            <rect x="3" y="7" width="10" height="7" fill="#539C24" />
            <rect x="7" y="9" width="2" height="3" fill="#141917" />
          </>
        );

      case 'emerald':
        return (
          <>
            <rect x="5" y="2" width="6" height="12" fill="#27C95B" />
            <rect x="3" y="4" width="10" height="8" fill="#27C95B" />
            <rect x="5" y="4" width="4" height="4" fill="#92E72C" />
          </>
        );

      case 'diamond':
        return (
          <>
            <rect x="5" y="2" width="6" height="12" fill="#00CDE8" />
            <rect x="3" y="4" width="10" height="8" fill="#00CDE8" />
            <rect x="5" y="4" width="4" height="4" fill="#B6FAFF" />
          </>
        );

      case 'gold':
        return (
          <>
            <rect x="3" y="4" width="10" height="8" fill="#EBC33F" />
            <rect x="5" y="5" width="4" height="3" fill="#FFF2A6" />
          </>
        );

      case 'redstone':
        return (
          <>
            <rect x="4" y="4" width="8" height="8" fill="#D82C26" />
            <rect x="6" y="3" width="4" height="10" fill="#D82C26" />
            <rect x="5" y="5" width="3" height="3" fill="#FF8580" />
          </>
        );

      case 'info':
      default:
        return (
          <>
            <rect x="2" y="2" width="12" height="12" fill="#141917" />
            <rect x="3" y="3" width="10" height="10" fill="#00CDE8" />
            <rect x="7" y="4" width="2" height="2" fill="#141917" />
            <rect x="7" y="7" width="2" height="5" fill="#141917" />
          </>
        );
    }
  };

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      shapeRendering="crispEdges"
      className={`inline-block flex-shrink-0 mc-pixelated ${className}`}
      aria-hidden="true"
    >
      {renderArt()}
    </svg>
  );
};
