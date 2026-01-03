function doPost(e) {
  try {
    // Parse the incoming request
    const data = JSON.parse(e.postData.contents);
    
    // Get the spreadsheet
    const sheetId = '18j7JkNtvrIny1zH1gK9mZqxx1J4mH6SKJJ8LR2QA6qs';
    const ss = SpreadsheetApp.openById(sheetId);
    
    // Extract data
    const timestamp = data.timestamp || new Date().toISOString();
    const date = new Date(timestamp);
    const dateStr = Utilities.formatDate(date, Session.getScriptTimeZone(), "yyyy-MM-dd");
    const timeStr = Utilities.formatDate(date, Session.getScriptTimeZone(), "HH:mm:ss");
    
    const type = data.type || '';
    const value = data.value || '';
    const description = data.description || '';
    const userName = data.userName || 'Unknown';
    const category = data.category || '';
    const mode = data.mode || '';
    
    // Determine which sheet to use based on type
    let sheetName;
    if (type === 'expense') {
      sheetName = 'Expenses';
    } else if (type === 'link') {
      sheetName = 'Links';
    } else if (type === 'note') {
      sheetName = 'Notes';
    } else {
      sheetName = 'Sheet1'; // fallback
    }
    
    // Get or create the sheet
    let sheet = ss.getSheetByName(sheetName);
    if (!sheet) {
      sheet = ss.insertSheet(sheetName);
      // Add headers
      if (sheetName === 'Expenses') {
        sheet.appendRow(['Date', 'Time', 'Name', 'Amount', 'Description', 'Category', 'Mode']);
      } else if (sheetName === 'Links') {
        sheet.appendRow(['Date', 'Time', 'Name', 'URL', 'Description', 'Category']);
      } else if (sheetName === 'Notes') {
        sheet.appendRow(['Date', 'Time', 'Name', 'Note', 'Category']);
      }
    }
    
    // Append row to appropriate sheet
    if (type === 'expense') {
      sheet.appendRow([dateStr, timeStr, userName, value, description, category, mode]);
    } else if (type === 'link') {
      sheet.appendRow([dateStr, timeStr, userName, value, description, category]);
    } else if (type === 'note') {
      sheet.appendRow([dateStr, timeStr, userName, description, category]);
    }
    
    // Log for debugging
    Logger.log('Data logged: ' + JSON.stringify({dateStr, timeStr, userName, type, value, description, category, mode}));
    
    // Return success
    return ContentService.createTextOutput(JSON.stringify({
      success: true,
      message: 'Data logged successfully to ' + sheetName
    })).setMimeType(ContentService.MimeType.JSON);
    
  } catch (error) {
    // Log error for debugging
    Logger.log('Error: ' + error.toString());
    
    // Return error
    return ContentService.createTextOutput(JSON.stringify({
      success: false,
      error: error.toString()
    })).setMimeType(ContentService.MimeType.JSON);
  }
}

function doGet(e) {
  return ContentService.createTextOutput(JSON.stringify({
    status: 'ok',
    message: 'Sheet logger is running'
  })).setMimeType(ContentService.MimeType.JSON);
}

// Test function to verify it works
function testLogging() {
  const testData = {
    postData: {
      contents: JSON.stringify({
        timestamp: new Date().toISOString(),
        type: 'expense',
        value: '100',
        description: 'test expense',
        userName: 'Test User',
        category: 'personal',
        mode: 'cash'
      })
    }
  };
  
  const result = doPost(testData);
  Logger.log(result.getContent());
}