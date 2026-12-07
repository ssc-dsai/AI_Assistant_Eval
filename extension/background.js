// Clicking the toolbar button opens the side panel. We open it ourselves, because the click then also
// allows screenshots of that tab (activeTab). The setting is stored by the browser, so switch it off explicitly.
chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: false });
chrome.action.onClicked.addListener((tab) => chrome.sidePanel.open({ windowId: tab.windowId }));
