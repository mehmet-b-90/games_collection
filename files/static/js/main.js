import {initializeUi, resetFilters, setQuickFilter} from './ui.js';
import {initializeCharts} from './charts.js';
import {initializeIgdbSearch} from './igdb-search.js';
import {deleteGame, initializeGameModal, openGameDetails, resetForm, saveGame} from './games.js';
import {deleteOwnAccount, initializeCoverTitlePosition, initializeSettingsTabs, initializeThemePicker, openAccountModal, saveAccount} from './account.js';
import {initializePwa} from './pwa.js';
import {initializeSteamImport} from './steam-import.js';
import {initializePlayStationImport} from './playstation.js';
import {initializeProfileAvatar} from './profile-avatar.js';

Object.assign(window, {
    resetFilters, setQuickFilter, resetForm, openGameDetails, saveGame, deleteGame,
    openAccountModal, saveAccount, deleteOwnAccount
});

initializeCoverTitlePosition();
initializeUi();
initializeCharts();
initializeIgdbSearch();
initializeGameModal();
initializeThemePicker();
initializeSettingsTabs();
initializeProfileAvatar();
initializePwa();
initializeSteamImport();
initializePlayStationImport();

import {initializeDiscovery} from './discover.js';
initializeDiscovery();

import {initializeFriends} from './friends.js';
initializeFriends();

import {initializeGameDefaults} from './game-defaults.js';
initializeGameDefaults();

import {initializeCoverStatus} from './cover-status.js';
initializeCoverStatus();
