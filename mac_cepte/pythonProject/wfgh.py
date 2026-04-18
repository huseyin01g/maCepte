import React,

{useState, useEffect}
from

'react';
import

{
    View,
    Text,
    TextInput,
    TouchableOpacity,
    FlatList,
    StyleSheet,
    ActivityIndicator,
    ScrollView,
    SafeAreaView,
    StatusBar,
    Alert,
    Platform
}
from

'react-native';
import

{Ionicons}
from

'@expo/vector-icons';
import

{StatusBar as ExpoStatusBar} from

'expo-status-bar';

// API
Configuration
const
API_KEY = 'a5a2b11163msh9a4b78f35e5afc8p15cd72jsnde7e92960e03';
const
API_HOST = 'free-api-live-football-data.p.rapidapi.com';
const
BASE_URL = `https: // ${API_HOST}
`;

export
default
function
FootballDataApp()
{
    const[activeTab, setActiveTab] = useState('players');
const[loading, setLoading] = useState(false);
const[error, setError] = useState(null);
const[data, setData] = useState([]);
const[rawResponse, setRawResponse] = useState('');

// Search
states
const[playerSearch, setPlayerSearch] = useState('messi');
const[teamSearch, setTeamSearch] = useState('barcelona');
const[leagueId, setLeagueId] = useState('39');
const[season, setSeason] = useState('2023');

// Test
API
on
start
useEffect(() = > {
    testAPI();
}, []);

const
testAPI = async () = > {
try {
const url = `${BASE_URL} / football-players-search?search=messi & limit=1`;
console.log('Testing API:', url);

const response = await fetch(url, {
method: 'GET',
headers: {
    'x-rapidapi-key': API_KEY,
    'x-rapidapi-host': API_HOST,
    'Accept': 'application/json',
},
});

const
text = await response.text();
console.log('Test response:', text.substring(0, 200));

if (response.ok)
{
    Alert.alert('✅ API Bağlantısı', 'API yanıt veriyor. Endpoint yapısını kontrol edin.');
} else {
    Alert.alert('❌ API Hatası', `Status: ${response.status}\n\n${text.substring(0, 100)}
`);
}
} catch(err)
{
    Alert.alert('❌ Bağlantı Hatası', err.message);
}
};

const
fetchData = async (endpoint, params = {}) = > {
setLoading(true);
setError(null);
setRawResponse('');
setData([]);

try {
const queryString = Object.keys(params)
.map(key = > `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
.join('&');

const url = `${BASE_URL} / ${endpoint}${queryString ? '?' + queryString: ''}`;

console.log('Fetching:', url);

const
controller = new
AbortController();
const
timeoutId = setTimeout(() = > controller.abort(), 15000);

const
response = await fetch(url, {
    method: 'GET',
    headers: {
        'x-rapidapi-key': API_KEY,
        'x-rapidapi-host': API_HOST,
        'Accept': 'application/json',
        'Content-Type': 'application/json',
    },
    signal: controller.signal
});

clearTimeout(timeoutId);

const
responseText = await response.text();
setRawResponse(responseText.substring(0, 300));

if (!response.ok)
{
    throw
new
Error(`HTTP ${response.status}: ${responseText | | 'Bilinmeyen hata'}
`);
}

let
result;
try {
result = JSON.parse(responseText);
} catch (e) {
throw new Error(`JSON Parse Hatası: $
    {responseText.substring(0, 100)}
`);
}

let
processedData = [];

if (Array.isArray(result)) {
processedData = result;
} else if (result.response & & Array.isArray(result.response)) {
processedData = result.response;
} else if (result.data & & Array.isArray(result.data)) {
processedData = result.data;
} else if (result.results & & Array.isArray(result.results)) {
processedData = result.results;
} else if (result.players & & Array.isArray(result.players)) {
processedData = result.players;
} else if (result.teams & & Array.isArray(result.teams)) {
processedData = result.teams;
} else if (result.leagues & & Array.isArray(result.leagues)) {
processedData = result.leagues;
} else if (result.fixtures & & Array.isArray(result.fixtures)) {
processedData = result.fixtures;
} else if (typeof result == = 'object' & & result != = null & & Object.keys(result).length > 0) {
processedData =[result];
}

if (processedData.length === 0) {
setError(`Boş yanıt.Ham veri: $
    {JSON.stringify(result).substring(0, 150)}
`);
} else {
    setData(processedData);
}

setLoading(false);
} catch(err)
{
console.error('Fetch error:', err);
setError(err.message);
setLoading(false);
}
};

const
searchPlayers = () = > {
if (!playerSearch.trim()) {
Alert.alert('Uyarı', 'Oyuncu adı girin');
return;
}
fetchData('football-players-search', {
    search: playerSearch.trim(),
    limit: '20'
});
};

const
searchTeams = () = > {
if (!teamSearch.trim()) {
Alert.alert('Uyarı', 'Takım adı girin');
return;
}
fetchData('football-teams-search', {
    search: teamSearch.trim(),
    limit: '20'
});
};

const
getLeagues = () = > {
    fetchData('football-get-all-leagues');
};

const
getFixtures = () = > {
    fetchData('football-get-fixtures', {
        league: leagueId,
        season: season,
        timezone: 'Europe/Istanbul'
    });
};

const
getLiveScores = () = > {
    fetchData('football-get-livescore', {timezone: 'Europe/Istanbul'});
};

const
getStandings = () = > {
    fetchData('football-get-standings', {
        leagueid: leagueId,
        season: season
    });
};

const
getTopScorers = () = > {
    fetchData('football-get-topscorers', {
        league: leagueId,
        season: season
    });
};

const
getTransfers = () = > {
    fetchData('football-get-transfers');
};

const
renderPlayerItem = ({item, index}) = > {
    const
player = item.player | | item;
const
stats = item.statistics?.[0] | | item.stats | | {};

return (
    < View style={styles.card} >
    < View style={styles.cardHeader} >
    < View style={styles.playerInfo} >
    < Text style={styles.playerName} >
    {player.name | | player.player_name | | player.fullname | | `Oyuncu ${index + 1}`}
    < / Text >
    < Text style={styles.playerTeam} >
    {stats.team?.name | | player.team_name | | player.club | | player.team | | 'Takım bilgisi yok'}
    < / Text >
    < / View >
    {(stats.games?.rating | | player.rating) & & (
    < View style={styles.ratingBadge} >
    < Text style={styles.ratingText} >
    {parseFloat(stats.games?.rating | | player.rating).toFixed(1)}
< / Text >
    < / View >
)}
< / View >

    < View
style = {styles.statsRow} >
        < StatItem
label = "Yaş"
value = {player.age | | player.player_age | | '-'} / >
        < StatItem
label = "Uyruk"
value = {player.nationality | | player.player_nationality | | '-'} / >
        < StatItem
label = "Pozisyon"
value = {stats.games?.position | | player.position | | player.player_type | | '-'} / >
< StatItem
label = "Boy"
value = {player.height | | '-'} / >
        < / View >

            {(stats.games | | stats.goals) & & (
                < View style={styles.detailedStats} >
                < Text style={styles.sectionTitle} > Sezon İstatistikleri < / Text >
                < View style={styles.statsGrid} >
                < StatBox label="Maç" value={stats.games?.appearences | | 0} / >
                < StatBox label="Gol" value={stats.goals?.total | | 0} / >
                < StatBox label="Asist" value={stats.goals?.assists | | 0} / >
                < StatBox label="Dakika" value={stats.games?.minutes | | 0} / >
                < StatBox label="Sarı" value={stats.cards?.yellow | | 0} / >
                < StatBox label="Kırmızı" value={stats.cards?.red | | 0} / >
                < / View >
                < / View >
            )}
            < / View >
);
};

const
renderTeamItem = ({item}) = > {
const
team = item.team | | item;

return (
    < View style={styles.card} >
    < View style={styles.teamHeader} >
    < View style={styles.logoPlaceholder} >
    < Ionicons name="shield" size={40} color="#4CAF50" / >
    < / View >
    < View style={styles.teamInfo} >
    < Text style={styles.teamName} > {team.name | | team.team_name | | '-'} < / Text >
    < Text style={styles.teamCountry} > {team.country | | team.team_country | | '-'} < / Text >
    {team.founded & & < Text style={styles.teamDetail} > Kuruluş: {team.founded} < / Text >}
    {team.code & & < Text style={styles.teamDetail} > Kod: {team.code} < / Text >}
    < / View >
    < / View >

    {item.venue & & (
    < View style={styles.venueInfo} >
    < Ionicons name="location" size={16} color="#666" / >
    < Text style={styles.venueText} >
    {item.venue.name} {item.venue.capacity & & `(${item.venue.capacity.toLocaleString()} kişi)`}
< / Text >
    < / View >
)}
< / View >
);
};

const
renderLeagueItem = ({item}) = > {
const
league = item.league | | item;
const
country = item.country | | {};

return (
    < View style={styles.card} >
    < View style={styles.leagueHeader} >
    < View style={[styles.logoPlaceholder, {backgroundColor: '#FFF9C4'}]} >
    < Ionicons name="trophy" size={32} color="#FFD700" / >
    < / View >
    < View style={styles.leagueInfo} >
    < Text style={styles.leagueName} > {league.name | | league.league_name | | '-'} < / Text >
    < Text style={styles.leagueCountry} > {country.name | | league.country | | '-'} < / Text >
    < Text style={styles.leagueType} > {league.type | | 'League'} < / Text >
    < / View >
    < / View >

    {item.seasons & & (
    < View style={styles.seasonInfo} >
    < Text style={styles.seasonText} >
    Aktif Sezon: {item.seasons.find(s = > s.current)?.year | | item.seasons[0]?.year}
< / Text >
    < / View >
)}
< / View >
);
};

const
renderFixtureItem = ({item}) = > {
const
fixture = item.fixture | | item;
const
teams = item.teams | | {};
const
goals = item.goals | | {};
const
league = item.league | | {};

const
status = fixture.status?.short | | 'NS';
const
isLive = ['1H', 'HT', '2H', 'ET', 'P', 'LIVE'].includes(status);
const
isFinished = status == = 'FT';

return (
    < View style={[styles.card, isLive & & styles.liveCard]} >
    < View style={styles.fixtureHeader} >
    < Text style={styles.fixtureDate} >
    {fixture.date ? new Date(fixture.date).toLocaleDateString('tr-TR'): '-'}
< / Text >
    < View
style = {[
    styles.statusBadge,
    isLive ? styles.liveBadge: isFinished ? styles.finishedBadge: styles.upcomingBadge
]} >
< Text
style = {styles.statusText} > {status} < / Text >
                                           < / View >
                                               < / View >

                                                   < View
style = {styles.teamsContainer} >
        < View
style = {styles.teamSide} >
        < Text
style = {styles.teamNameFixture} > {teams.home?.name | | 'Ev Sahibi'} < / Text >
                                                                          < Text
style = {[styles.score, isLive & & styles.liveScore]} > {goals.home ?? '-'} < / Text >
                                                                                < / View >

                                                                                    < Text
style = {styles.vsText} > VS < / Text >

                                 < View
style = {styles.teamSide} >
        < Text
style = {styles.teamNameFixture} > {teams.away?.name | | 'Deplasman'} < / Text >
                                                                          < Text
style = {[styles.score, isLive & & styles.liveScore]} > {goals.away ?? '-'} < / Text >
                                                                                < / View >
                                                                                    < / View >

                                                                                        < View
style = {styles.fixtureFooter} >
        < Text
style = {styles.leagueNameFixture} > {league.name | | '-'} < / Text >
                                                               {fixture.referee & & < Text
style = {styles.referee} > Hakem: {fixture.referee} < / Text >}
{fixture.status?.elapsed & & < Text
style = {styles.elapsedTime} >⏱️
{fixture.status.elapsed}
'</Text>}
< / View >
    < / View >
);
};

const
StatItem = ({label, value}) = > (
    < View style={styles.statItem} >
    < Text style={styles.statLabel} > {label} < / Text >
    < Text style={styles.statValue} > {value} < / Text >
    < / View >
);

const
StatBox = ({label, value}) = > (
    < View style={styles.statBox} >
    < Text style={styles.statBoxValue} > {value} < / Text >
    < Text style={styles.statBoxLabel} > {label} < / Text >
    < / View >
);

const
renderContent = () = > {
if (loading)
{
return (
    < View style={styles.centerContainer} >
    < ActivityIndicator size="large" color="#4CAF50" / >
    < Text style={styles.loadingText} > Veriler yükleniyor...< / Text >
    < / View >
);
}

if (error) {
return (
    < ScrollView style={styles.errorContainer} >
    < Ionicons name="alert-circle" size={48} color="#f44336" / >
    < Text style={styles.errorText} > Hata Oluştu < / Text >
    < Text style={styles.errorDetail} > {error} < / Text >

    {rawResponse ? (
    < View style={styles.rawBox} >
    < Text style={styles.rawTitle} > Ham Yanıt (İlk 300 karakter): < / Text >
                                                                       < Text
style = {styles.rawText} > {rawResponse} < / Text >
                                             < / View >
): null}

< TouchableOpacity
style = {styles.retryButton}
onPress = {() = > {
if (activeTab === 'players')
searchPlayers();
else if (activeTab === 'teams') searchTeams();
else if (activeTab == = 'leagues') getLeagues();
else if (activeTab == = 'fixtures') getFixtures();
}} >
< Text style={styles.retryButtonText} > Tekrar Dene < / Text >
< / TouchableOpacity >

< TouchableOpacity style={[styles.retryButton, {backgroundColor: '#2196F3', marginTop: 10}]} onPress = {testAPI} >
                                                                                                       < Text
style = {styles.retryButtonText} > API
Test
Et < / Text >
       < / TouchableOpacity >
           < / ScrollView >
);
}

if (data.length === 0) {
return (
    < View style={styles.centerContainer} >
    < Ionicons name="search" size={48} color="#ccc" / >
    < Text style={styles.emptyText} > Veri bulunamadı < / Text >
    < Text style={styles.emptySubText} > Arama yapın veya yukarıdan seçim yapın < / Text >
    < TouchableOpacity style={styles.testSmallButton} onPress={testAPI} >
    < Text style={styles.testSmallButtonText} > API Test Et < / Text >
    < / TouchableOpacity >
    < / View >
);
}

switch(activeTab)
{
case
'players':
return < FlatList
data = {data}
keyExtractor = {(item, i) = > `p${i}
`} renderItem = {renderPlayerItem}
contentContainerStyle = {styles.listContainer} / >;
case
'teams':
return < FlatList
data = {data}
keyExtractor = {(item, i) = > `t${i}
`} renderItem = {renderTeamItem}
contentContainerStyle = {styles.listContainer} / >;
case
'leagues':
return < FlatList
data = {data}
keyExtractor = {(item, i) = > `l${i}
`} renderItem = {renderLeagueItem}
contentContainerStyle = {styles.listContainer} / >;
case
'fixtures':
return < FlatList
data = {data}
keyExtractor = {(item, i) = > `f${i}
`} renderItem = {renderFixtureItem}
contentContainerStyle = {styles.listContainer} / >;
default:
return null;
}
};

return (
    < SafeAreaView style={styles.container} >
    < ExpoStatusBar style="light" backgroundColor="#1B5E20" / >

    < View style={styles.header} >
    < Text style={styles.headerTitle} > ⚽ Football Data < / Text >
    < Text style={styles.headerSubtitle} > {API_HOST} < / Text >
    < TouchableOpacity onPress={testAPI} style={styles.testButton} >
    < Text style={styles.testButtonText} > 🔌 API Test < / Text >
    < / TouchableOpacity >
    < / View >

    < ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.quickActions} >
    < TouchableOpacity style={styles.quickButton} onPress={getLiveScores} >
    < Ionicons name="radio-button-on" size={20} color="#fff" / >
    < Text style={styles.quickButtonText} > Canlı < / Text >
    < / TouchableOpacity >
    < TouchableOpacity style={styles.quickButton} onPress={getStandings} >
    < Ionicons name="list" size={20} color="#fff" / >
    < Text style={styles.quickButtonText} > Puan < / Text >
    < / TouchableOpacity >
    < TouchableOpacity style={styles.quickButton} onPress={getTopScorers} >
    < Ionicons name="football" size={20} color="#fff" / >
    < Text style={styles.quickButtonText} > Gol < / Text >
    < / TouchableOpacity >
    < TouchableOpacity style={styles.quickButton} onPress={getTransfers} >
    < Ionicons name="swap-horizontal" size={20} color="#fff" / >
    < Text style={styles.quickButtonText} > Transfer < / Text >
    < / TouchableOpacity >
    < / ScrollView >

    < View style={styles.searchContainer} >
    {activeTab == = 'players' & & (
    < View style={styles.searchBox} >
    < TextInput
    style={styles.input}
    placeholder="Oyuncu ara (örn: messi)..."
    value={playerSearch}
    onChangeText={setPlayerSearch}
    onSubmitEditing={searchPlayers}
    autoCapitalize="none"
    / >
    < TouchableOpacity style={styles.searchButton} onPress={searchPlayers} >
    < Ionicons name="search" size={20} color="#fff" / >
    < / TouchableOpacity >
    < / View >
)}

{activeTab == = 'teams' & & (
    < View style={styles.searchBox} >
    < TextInput
    style={styles.input}
    placeholder="Takım ara (örn: barcelona)..."
    value={teamSearch}
    onChangeText={setTeamSearch}
    onSubmitEditing={searchTeams}
    autoCapitalize="none"
    / >
    < TouchableOpacity style={styles.searchButton} onPress={searchTeams} >
    < Ionicons name="search" size={20} color="#fff" / >
    < / TouchableOpacity >
    < / View >
)}

{(activeTab === 'fixtures' | | activeTab == = 'leagues') & & (
    < View style={styles.searchRow} >
    < TextInput
    style={[styles.input, {flex: 1, marginRight: 5}]}
    placeholder="Lig ID"
    value={leagueId}
    onChangeText={setLeagueId}
    keyboardType="numeric"
    / >
    < TextInput
    style={[styles.input, {flex: 1, marginRight: 5}]}
    placeholder="Sezon"
    value={season}
    onChangeText={setSeason}
    keyboardType="numeric"
    / >
    < TouchableOpacity
    style={styles.searchButton}
    onPress={activeTab == = 'fixtures' ? getFixtures: getLeagues}
    >
    < Ionicons name={activeTab == = 'fixtures' ? "football": "globe"} size={20} color="#fff" / >
    < / TouchableOpacity >
    < / View >
)}
< / View >

    < View
style = {styles.tabContainer} >
        {['players', 'teams', 'leagues', 'fixtures'].map((tab) = > (
    < TouchableOpacity
    key={tab}
    style={[styles.tab, activeTab == = tab & & styles.activeTab]}
    onPress={() = > {setActiveTab(tab);
setData([]);
setError(null);}}
>
< Text
style = {[styles.tabText, activeTab == = tab & & styles.activeTabText]} >
{tab == = 'players' ? 'Oyuncular': tab == = 'teams' ? 'Takımlar': tab == = 'leagues' ? 'Ligler': 'Maçlar'}
< / Text >
    < / TouchableOpacity >
))}
< / View >

    < View
style = {styles.content} > {renderContent()} < / View >
                                                 < / SafeAreaView >
);
}

const
styles = StyleSheet.create({
    container: {flex: 1, backgroundColor: '#f5f5f5'},
    header: {backgroundColor: '#1B5E20', padding: 20,
             paddingTop: Platform.OS == = 'android' ? 40: 20, alignItems: 'center'},
headerTitle: {fontSize: 24, fontWeight: 'bold', color: '#fff'},
headerSubtitle: {fontSize: 11, color: '#A5D6A7', marginTop: 4},
testButton: {marginTop: 10, backgroundColor: 'rgba(255,255,255,0.2)', paddingHorizontal: 20, paddingVertical: 8,
             borderRadius: 20},
testButtonText: {color: '#fff', fontSize: 12, fontWeight: '600'},
quickActions: {backgroundColor: '#2E7D32', paddingHorizontal: 10, paddingVertical: 10, maxHeight: 60},
quickButton: {flexDirection: 'row', alignItems: 'center', backgroundColor: 'rgba(255,255,255,0.2)',
              paddingHorizontal: 15, paddingVertical: 8, borderRadius: 20, marginRight: 10},
quickButtonText: {color: '#fff', marginLeft: 5, fontWeight: '600', fontSize: 12},
searchContainer: {backgroundColor: '#fff', padding: 15, borderBottomWidth: 1, borderBottomColor: '#e0e0e0'},
searchBox: {flexDirection: 'row', alignItems: 'center'},
searchRow: {flexDirection: 'row', alignItems: 'center'},
input: {flex: 1, height: 45, borderWidth: 1, borderColor: '#ddd', borderRadius: 8, paddingHorizontal: 15, fontSize: 16,
        backgroundColor: '#fafafa'},
searchButton: {backgroundColor: '#4CAF50', width: 45, height: 45, borderRadius: 8, justifyContent: 'center',
               alignItems: 'center', marginLeft: 10},
tabContainer: {flexDirection: 'row', backgroundColor: '#fff', borderBottomWidth: 1, borderBottomColor: '#e0e0e0'},
tab: {flex: 1, paddingVertical: 15, alignItems: 'center'},
activeTab: {borderBottomWidth: 3, borderBottomColor: '#4CAF50'},
tabText: {color: '#666', fontWeight: '600'},
activeTabText: {color: '#4CAF50'},
content: {flex: 1},
listContainer: {padding: 15},
centerContainer: {flex: 1, justifyContent: 'center', alignItems: 'center', padding: 20},
loadingText: {marginTop: 10, color: '#666'},
errorContainer: {flex: 1, padding: 20},
errorText: {color: '#f44336', fontSize: 18, fontWeight: 'bold', textAlign: 'center', marginTop: 10},
errorDetail: {color: '#666', textAlign: 'center', marginTop: 5, marginBottom: 20, fontSize: 12},
rawBox: {backgroundColor: '#f5f5f5', padding: 10, borderRadius: 8, marginVertical: 10, width: '100%'},
rawTitle: {fontWeight: 'bold', fontSize: 12, marginBottom: 5, color: '#333'},
rawText: {fontFamily: Platform.OS == = 'ios' ? 'Courier': 'monospace', fontSize: 11, color: '#666'},
retryButton: {backgroundColor: '#4CAF50', paddingHorizontal: 20, paddingVertical: 12, borderRadius: 8,
              alignSelf: 'center', marginTop: 10},
retryButtonText: {color: '#fff', fontWeight: 'bold'},
emptyText: {color: '#999', marginTop: 10, fontSize: 16},
emptySubText: {color: '#bbb', marginTop: 5, fontSize: 14, textAlign: 'center'},
testSmallButton: {marginTop: 15, backgroundColor: '#2196F3', paddingHorizontal: 15, paddingVertical: 8,
                  borderRadius: 8},
testSmallButtonText: {color: '#fff', fontSize: 12},
card: {backgroundColor: '#fff', borderRadius: 12, padding: 16, marginBottom: 12, shadowColor: '#000',
       shadowOffset: {width: 0, height: 2}, shadowOpacity: 0.1, shadowRadius: 4, elevation: 3},
liveCard: {borderLeftWidth: 4, borderLeftColor: '#f44336'},
cardHeader: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12},
playerInfo: {flex: 1},
playerName: {fontSize: 18, fontWeight: 'bold', color: '#1B5E20'},
playerTeam: {fontSize: 14, color: '#666', marginTop: 2},
ratingBadge: {backgroundColor: '#4CAF50', width: 40, height: 40, borderRadius: 20, justifyContent: 'center',
              alignItems: 'center'},
ratingText: {color: '#fff', fontWeight: 'bold', fontSize: 16},
statsRow: {flexDirection: 'row', justifyContent: 'space-around', paddingVertical: 10, borderTopWidth: 1,
           borderTopColor: '#f0f0f0', borderBottomWidth: 1, borderBottomColor: '#f0f0f0'},
statItem: {alignItems: 'center'},
statLabel: {fontSize: 12, color: '#999'},
statValue: {fontSize: 14, fontWeight: 'bold', color: '#333', marginTop: 2},
detailedStats: {marginTop: 12},
sectionTitle: {fontSize: 14, fontWeight: '600', color: '#666', marginBottom: 8},
statsGrid: {flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between'},
statBox: {backgroundColor: '#f5f5f5', borderRadius: 8, padding: 10, alignItems: 'center', width: '30%',
          marginBottom: 8},
statBoxValue: {fontSize: 18, fontWeight: 'bold', color: '#1B5E20'},
statBoxLabel: {fontSize: 11, color: '#666', marginTop: 2},
teamHeader: {flexDirection: 'row', alignItems: 'center'},
logoPlaceholder: {width: 60, height: 60, backgroundColor: '#E8F5E9', borderRadius: 30, justifyContent: 'center',
                  alignItems: 'center', marginRight: 15},
teamInfo: {flex: 1},
teamName: {fontSize: 18, fontWeight: 'bold', color: '#1B5E20'},
teamCountry: {fontSize: 14, color: '#666', marginTop: 2},
teamDetail: {fontSize: 12, color: '#999', marginTop: 2},
venueInfo: {flexDirection: 'row', alignItems: 'center', marginTop: 10, paddingTop: 10, borderTopWidth: 1,
            borderTopColor: '#f0f0f0'},
venueText: {marginLeft: 5, color: '#666', fontSize: 13},
leagueHeader: {flexDirection: 'row', alignItems: 'center'},
leagueInfo: {flex: 1},
leagueName: {fontSize: 16, fontWeight: 'bold', color: '#1B5E20'},
leagueCountry: {fontSize: 14, color: '#666'},
leagueType: {fontSize: 12, color: '#999', marginTop: 2},
seasonInfo: {marginTop: 10, paddingTop: 10, borderTopWidth: 1, borderTopColor: '#f0f0f0'},
seasonText: {color: '#666', fontSize: 13},
fixtureHeader: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12},
fixtureDate: {color: '#666', fontSize: 13},
statusBadge: {paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12},
liveBadge: {backgroundColor: '#f44336'},
finishedBadge: {backgroundColor: '#4CAF50'},
upcomingBadge: {backgroundColor: '#FF9800'},
statusText: {color: '#fff', fontSize: 12, fontWeight: 'bold'},
teamsContainer: {flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 15},
teamSide: {flex: 1, alignItems: 'center'},
teamNameFixture: {fontSize: 14, fontWeight: '600', textAlign: 'center', color: '#333'},
score: {fontSize: 24, fontWeight: 'bold', color: '#1B5E20', marginTop: 5},
liveScore: {color: '#f44336'},
vsText: {fontSize: 12, color: '#999', fontWeight: 'bold', marginHorizontal: 10},
fixtureFooter: {marginTop: 10, paddingTop: 10, borderTopWidth: 1, borderTopColor: '#f0f0f0'},
leagueNameFixture: {fontSize: 13, color: '#666', fontWeight: '600'},
referee: {fontSize: 12, color: '#999', marginTop: 2},
elapsedTime: {fontSize: 12, color: '#f44336', fontWeight: 'bold', marginTop: 2},
});