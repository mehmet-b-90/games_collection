import {initializeUi, resetFilters, setQuickFilter} from './ui.js';
import {initializeCharts} from './charts.js';
import {initializeIgdbSearch} from './igdb-search.js';
import {deleteGame, initializeGameModal, saveGame} from './games.js';
import {deleteOwnAccount, initializeCoverTitlePosition, initializeSettingsTabs, initializeThemePicker, openAccountModal, saveAccount} from './account.js';
import {initializeSteamImport} from './steam-import.js';
import {initializePlayStationImport} from './playstation.js';
import {initializeProfileAvatar} from './profile-avatar.js';
import {initializeRecommendations} from './recommendations.js';
import {initializeGenreRefresh} from './game-genres.js';

Object.assign(window, {
    resetFilters, setQuickFilter, saveGame, deleteGame,
    openAccountModal, saveAccount, deleteOwnAccount
});

initializeCoverTitlePosition();
initializeUi();
initializeCharts();
initializeIgdbSearch();
initializeGameModal();
initializeRecommendations();
initializeThemePicker();
initializeSettingsTabs();
initializeProfileAvatar();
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
initializeGenreRefresh();
