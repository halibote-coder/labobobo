
new Vue({
    el: '#mobileMoodApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        currentTab: 'all',
        visitedUserId: null,
        isViewingUser: false,

        moods: [],
        friends: [],
        profileMoods: [],
        profileStats: {
            moods_count: 0,
            followers_count: 0,
            following_count: 0
        },

        loading: false,
        loadingMore: false,
        hasMore: false,
        currentPage: 1,
        pageSize: 10,

        showPublishModal: false,
        showImagePreview: false,
        showAvatarUpload: false,
        showEditProfile: false,
        showMessageModal: false,
        previewImages: [],
        currentImageIndex: 0,
        imageScale: 1,
        imageTouchStartX: 0,
        imageTouchStartY: 0,
        imageTouchDistance: 0,

        unreadMessageCount: 0,

        publishing: false,
        uploadProgress: 0,

        refreshing: false,
        refreshTranslate: 0,
        refreshStartY: 0,
        refreshThreshold: 60,

        publishForm: {
            content: '',
            location: '',
            visibility: 'public',
            images: []
        },

        editProfileForm: {
            username: '',
            email: '',
            bio: '',
            location: ''
        },

        messageForm: {
            content: ''
        },

        showMoodMenuModal: false,
        selectedMood: null,
        showReportModal: false,
        reportForm: {
            reason: '',
            description: ''
        },
        showEditMoodModal: false,
        editMoodForm: {
            id: null,
            content: '',
            location: '',
            visibility: 'public'
        },
        showEmojiPicker: false,
        showFriendPicker: false,
        loadingFriends: false,
        emojiList: [
            '😀', '😃', '😄', '😁', '😆', '😅', '😂', '🤣', '😊', '😇',
            '🙂', '🙃', '😉', '😌', '😍', '🥰', '😘', '😗', '😙', '😚',
            '😋', '😛', '😜', '🤪', '😝', '🤑', '🤗', '🤭', '🤫', '🤔',
            '🤐', '🤨', '😐', '😑', '😶', '😏', '😒', '🙄', '😬', '🤥',
            '😌', '😔', '😪', '🤤', '😴', '😷', '🤒', '🤕', '🤢', '🤮',
            '🤧', '🥵', '🥶', '🥴', '😵', '🤯', '🤠', '🥳', '😎', '🤓',
            '🧐', '😕', '😟', '🙁', '☹️', '😮', '😯', '😲', '😳', '🥺',
            '😦', '😧', '😨', '😰', '😥', '😢', '😭', '😱', '😖', '😣',
            '😞', '😓', '😩', '😫', '🥱', '😤', '😡', '😠', '🤬', '😈',
            '👿', '💀', '☠️', '💩', '🤡', '👹', '👺', '👻', '👽', '👾',
            '🤖', '😺', '😸', '😹', '😻', '😼', '😽', '🙀', '😿', '😾',
            '🙈', '🙉', '🙊', '💋', '💌', '💘', '💝', '💖', '💗', '💓',
            '💞', '💕', '💟', '❣️', '💔', '❤️', '🧡', '💛', '💚', '💙',
            '💜', '🖤', '🤍', '🤎', '💯', '💢', '💥', '💫', '💦', '💨',
            '🕳️', '💣', '💬', '🗯️', '💭', '💤', '👋', '🤚', '🖐️', '✋',
            '🖖', '👌', '🤏', '✌️', '🤞', '🤟', '🤘', '🤙', '👈', '👉',
            '👆', '🖕', '👇', '☝️', '👍', '👎', '✊', '👊', '🤛', '🤜',
            '👏', '🙌', '👐', '🤲', '🤝', '🙏', '✍️', '💅', '🤳', '💪',
            '🦵', '🦶', '👂', '🦻', '👃', '🧠', '🦷', '🦴', '👀', '👁️',
            '👅', '👄', '💋', '🩸', '👶', '👧', '🧒', '👦', '👩', '🧑',
            '👨', '👩‍🦱', '🧑‍🦱', '👨‍🦱', '👩‍🦰', '🧑‍🦰', '👨‍🦰', '👱‍♀️', '👱', '👱‍♂️',
            '👩‍🦳', '🧑‍🦳', '👨‍🦳', '👩‍🦲', '🧑‍🦲', '👨‍🦲', '🧔', '👵', '🧓', '👴',
            '👲', '👳‍♀️', '👳', '👳‍♂️', '🧕', '👼', '🎅', '🤶', '🦸‍♀️', '🦸',
            '🦸‍♂️', '🦹‍♀️', '🦹', '🦹‍♂️', '🧙‍♀️', '🧙', '🧙‍♂️', '🧚‍♀️', '🧚', '🧚‍♂️',
            '🧛‍♀️', '🧛', '🧛‍♂️', '🧜‍♀️', '🧜', '🧜‍♂️', '🧝‍♀️', '🧝', '🧝‍♂️', '🧞‍♀️',
            '🧞', '🧞‍♂️', '🧟‍♀️', '🧟', '🧟‍♂️', '💆', '💆‍♂️', '💇', '💇‍♂️', '🚶',
            '🚶‍♀️', '🧍', '🧍‍♀️', '🧎', '🧎‍♀️', '🧑‍🦯', '👨‍🦯', '👩‍🦯', '🧑‍🦼', '👨‍🦼',
            '👩‍🦼', '🧑‍🦽', '👨‍🦽', '👩‍🦽', '🏃', '🏃‍♀️', '💃', '🕺', '🕴️', '👯',
            '👯‍♂️', '🧖', '🧖‍♂️', '🧗', '🧗‍♀️', '🤺', '🏇', '⛷️', '🏂', '🏌️',
            '🏌️‍♀️', '🏄', '🏄‍♀️', '🚣', '🚣‍♀️', '🏊', '🏊‍♀️', '⛹️', '⛹️‍♀️', '🏋️',
            '🏋️‍♀️', '🚴', '🚴‍♀️', '🚵', '🚵‍♀️', '🤸', '🤸‍♀️', '🤼', '🤼‍♀️', '🤽',
            '🤽‍♀️', '🤾', '🤾‍♀️', '🤹', '🤹‍♀️', '🧘', '🧘‍♀️', '🛀', '🛌', '👭',
            '👫', '👬', '💏', '👩‍❤️‍💋‍👨', '👨‍❤️‍💋‍👨', '👩‍❤️‍💋‍👩', '💑', '👩‍❤️‍👨', '👨‍❤️‍👨',
            '👩‍❤️‍👩', '👪', '👨‍👩‍👦', '👨‍👩‍👧', '👨‍👩‍👧‍👦', '👨‍👩‍👦‍👦', '👨‍👩‍👧‍👧', '👨‍👨‍👦', '👨‍👨‍👧', '👨‍👨‍👧‍👦',
            '👨‍👨‍👦‍👦', '👨‍👨‍👧‍👧', '👩‍👩‍👦', '👩‍👩‍👧', '👩‍👩‍👧‍👦', '👩‍👩‍👦‍👦', '👩‍👩‍👧‍👧', '👨‍👦', '👨‍👦‍👦',
            '👨‍👧', '👨‍👧‍👦', '👨‍👧‍👧', '👩‍👦', '👩‍👦‍👦', '👩‍👧', '👩‍👧‍👦', '👩‍👧‍👧', '🗣️', '👤',
            '👥', '👣', '🐵', '🐒', '🦍', '🦧', '🐶', '🐕', '🦮', '🐕‍🦺',
            '🐩', '🐺', '🦊', '🦝', '🐱', '🐈', '🐈‍⬛', '🦁', '🐯', '🐅',
            '🐆', '🐴', '🐎', '🦄', '🦓', '🦌', '🦬', '🐮', '🐂', '🐃',
            '🐄', '🐷', '🐖', '🐗', '🐽', '🐏', '🐑', '🐐', '🐪', '🐫',
            '🦙', '🦒', '🐘', '🦣', '🦏', '🦛', '🐭', '🐁', '🐀', '🐹',
            '🐰', '🐇', '🐿️', '🦫', '🦔', '🦇', '🐻', '🐻‍❄️', '🐨', '🐼',
            '🦥', '🦦', '🦨', '🦘', '🦡', '🐾', '🦃', '🐔', '🐓', '🐣',
            '🐤', '🐥', '🐦', '🐧', '🕊️', '🦅', '🦆', '🦢', '🦉', '🦤',
            '🪶', '🦩', '🦚', '🦜', '🐸', '🐊', '🐢', '🦎', '🐍', '🐲',
            '🐉', '🦕', '🦖', '🐳', '🐋', '🐬', '🦭', '🐟', '🐠', '🐡',
            '🦈', '🐙', '🐚', '🐌', '🦋', '🐛', '🐜', '🐝', '🪲', '🐞',
            '🦗', '🪳', '🕷️', '🕸️', '🦂', '🦟', '🪰', '🪱', '🦠', '💐',
            '🌸', '💮', '🏵️', '🌹', '🥀', '🌺', '🌻', '🌼', '🌷', '🌱',
            '🪴', '🌲', '🌳', '🌴', '🌵', '🌾', '🌿', '☘️', '🍀', '🍁',
            '🍂', '🍃', '🍇', '🍈', '🍉', '🍊', '🍋', '🍌', '🍍', '🥭',
            '🍎', '🍏', '🍐', '🍑', '🍒', '🍓', '🫐', '🥝', '🍅', '🫒',
            '🥥', '🥑', '🍆', '🥔', '🥕', '🌽', '🌶️', '🫑', '🥒', '🥬',
            '🥦', '🧄', '🧅', '🍄', '🥜', '🌰', '🍞', '🥐', '🥖', '🥨',
            '🥯', '🥞', '🧇', '🧀', '🍖', '🍗', '🥩', '🥓', '🍔', '🍟',
            '🍕', '🌭', '🥪', '🌮', '🌯', '🫔', '🥙', '🧆', '🥚', '🍳',
            '🥘', '🍲', '🫕', '🥣', '🥗', '🍿', '🧈', '🧂', '🥫', '🍱',
            '🍘', '🍙', '🍚', '🍛', '🍜', '🍝', '🍠', '🍢', '🍣', '🍤',
            '🍥', '🥮', '🍡', '🥟', '🥠', '🥡', '🦀', '🦞', '🦐', '🦑',
            '🦪', '🍦', '🍧', '🍨', '🍩', '🍪', '🎂', '🍰', '🧁', '🥧',
            '🍫', '🍬', '🍭', '🍮', '🍯', '🍼', '🥛', '☕', '🫖', '🍵',
            '🍶', '🍾', '🍷', '🍸', '🍹', '🍺', '🍻', '🥂', '🥃', '🥤',
            '🧋', '🧃', '🧉', '🧊', '🥢', '🍽️', '🍴', '🥄', '🔪', '🏺',
            '🌍', '🌎', '🌏', '🌐', '🗺️', '🗾', '🧭', '🏔️', '⛰️', '🌋',
            '🗻', '🏕️', '🏖️', '🏜️', '🏝️', '🏞️', '🏟️', '🏛️', '🏗️', '🧱',
            '🏘️', '🏚️', '🏠', '🏡', '🏢', '🏣', '🏤', '🏥', '🏦', '🏨',
            '🏩', '🏪', '🏫', '🏬', '🏭', '🏯', '🏰', '💒', '🗼', '🗽',
            '⛪', '🕌', '🛕', '🕍', '⛩️', '🕋', '⛲', '⛺', '🌁', '🌃',
            '🏙️', '🌄', '🌅', '🌆', '🌇', '🌉', '♨️', '🎠', '🎡', '🎢',
            '💈', '🎪', '🚂', '🚃', '🚄', '🚅', '🚆', '🚇', '🚈', '🚉',
            '🚊', '🚝', '🚞', '🚋', '🚌', '🚍', '🚎', '🚐', '🚑', '🚒',
            '🚓', '🚔', '🚕', '🚖', '🚗', '🚘', '🚙', '🛻', '🚚', '🚛',
            '🚜', '🏎️', '🏍️', '🛵', '🦽', '🦼', '🛺', '🚲', '🛴', '🛹',
            '🛼', '🚏', '🛣️', '🛤️', '🛢️', '⛽', '🚨', '🚥', '🚦', '🛑',
            '🚧', '⚓', '⛵', '🛶', '🚤', '🛳️', '⛴️', '🛥️', '🚢', '✈️',
            '🛩️', '🛫', '🛬', '🪂', '💺', '🚁', '🚟', '🚠', '🚡', '🛰️',
            '🚀', '🛸', '🛎️', '🧳', '⌛', '⏳', '⌚', '⏰', '⏱️', '⏲️',
            '🕰️', '🕛', '🕧', '🕐', '🕜', '🕑', '🕝', '🕒', '🕞', '🕓',
            '🕟', '🕔', '🕠', '🕕', '🕡', '🕖', '🕢', '🕗', '🕣', '🕘',
            '🕤', '🕙', '🕥', '🕚', '🕦', '🌑', '🌒', '🌓', '🌔', '🌕',
            '🌖', '🌗', '🌘', '🌙', '🌚', '🌛', '🌜', '🌡️', '☀️', '🌝',
            '🌞', '⭐', '🌟', '🌠', '☁️', '⛅', '⛈️', '🌤️', '🌥️', '🌦️',
            '🌧️', '🌨️', '🌩️', '🌪️', '🌫️', '🌬️', '🌀', '🌈', '🌂', '☂️',
            '☔', '⛱️', '⚡', '❄️', '☃️', '⛄', '☄️', '🔥', '💧', '🌊',
            '🎃', '🎄', '🎆', '🎇', '🧨', '✨', '🎈', '🎉', '🎊', '🎋',
            '🎍', '🎎', '🎏', '🎐', '🎑', '🧧', '🎀', '🎁', '🎗️', '🎟️',
            '🎫', '🎖️', '🏆', '🏅', '🥇', '🥈', '🥉', '⚽', '⚾', '🥎',
            '🏀', '🏐', '🏈', '🏉', '🎾', '🥏', '🎳', '🏏', '🏑', '🏒',
            '🥍', '🏓', '🏸', '🥊', '🥋', '🥅', '⛳', '⛸️', '🎣', '🤿',
            '🎽', '🎿', '🛷', '🥌', '🎯', '🪀', '🪁', '🎱', '🔮', '🪄',
            '🧿', '🎮', '🕹️', '🎰', '🎲', '🧩', '🧸', '♠️', '♥️', '♦️',
            '♣️', '♟️', '🃏', '🀄', '🎴', '🎭', '🖼️', '🎨', '🧵', '🪡',
            '🧶', '👓', '🕶️', '🥽', '🥼', '🦺', '👔', '👕', '👖', '🧣',
            '🧤', '🧥', '🧦', '👗', '👘', '🥻', '🩱', '🩲', '🩳', '👙',
            '👚', '👛', '👜', '👝', '🛍️', '🎒', '🩴', '👞', '👟', '🥾',
            '🥿', '👠', '👡', '🩰', '👢', '👑', '👒', '🎩', '🎓', '🧢',
            '🪖', '⛑️', '📿', '💄', '💍', '💎', '🔇', '🔈', '🔉', '🔊',
            '📢', '📣', '📯', '🔔', '🔕', '🎼', '🎵', '🎶', '🎙️', '🎚️',
            '🎛️', '🎤', '🎧', '📻', '🎷', '🎸', '🎹', '🎺', '🎻', '🪕',
            '🥁', '📱', '📲', '☎️', '📞', '📟', '📠', '🔋', '🔌', '💻',
            '🖥️', '🖨️', '⌨️', '🖱️', '🖲️', '💽', '💾', '💿', '📀', '🧮',
            '🎥', '🎞️', '📽️', '🎬', '📺', '📷', '📸', '📹', '📼', '🔍',
            '🔎', '🕯️', '💡', '🔦', '🏮', '🪔', '📔', '📕', '📖', '📗',
            '📘', '📙', '📚', '📓', '📒', '📃', '📜', '📄', '📰', '🗞️',
            '📑', '🔖', '🏷️', '💰', '💴', '💵', '💶', '💷', '💸', '💳',
            '🧾', '💹', '✉️', '📧', '📨', '📩', '📤', '📥', '📦', '📫',
            '📪', '📬', '📭', '📮', '🗳️', '✏️', '✒️', '🖋️', '🖊️', '🖌️',
            '🖍️', '📝', '💼', '📁', '📂', '🗂️', '📅', '📆', '🗒️', '🗓️',
            '📇', '📈', '📉', '📊', '📋', '📌', '📍', '📎', '🖇️', '📏',
            '📐', '✂️', '🗃️', '🗄️', '🗑️', '🔒', '🔓', '🔏', '🔐', '🔑',
            '🗝️', '🔨', '🪓', '⛏️', '⚒️', '🛠️', '🗡️', '⚔️', '🔫', '🪃',
            '🏹', '🛡️', '🪚', '🔧', '🪛', '🔩', '⚙️', '🗜️', '⚖️', '🦯',
            '🔗', '⛓️', '🪝', '🧰', '🧲', '⚗️', '🧪', '🧫', '🧬', '🔬',
            '🔭', '📡', '💉', '🩸', '💊', '🩹', '🩺', '🚪', '🛗', '🪞',
            '🪟', '🛏️', '🛋️', '🪑', '🚽', '🪠', '🚿', '🛁', '🪤', '🪒',
            '🧴', '🧷', '🧹', '🧺', '🧻', '🪣', '🧼', '🪥', '🧽', '🧯',
            '🛒', '🚬', '⚰️', '🪦', '⚱️', '🗿', '🪧', '🏧', '🚮', '🚰',
            '♿', '🚹', '🚺', '🚻', '🚼', '🚾', '🛂', '🛃', '🛄', '🛅',
            '⚠️', '🚸', '⛔', '🚫', '🚳', '🚭', '🚯', '🚱', '🚷', '📵',
            '🔞', '☢️', '☣️', '⬆️', '↗️', '➡️', '↘️', '⬇️', '↙️', '⬅️',
            '↖️', '↕️', '↔️', '↩️', '↪️', '⤴️', '⤵️', '🔃', '🔄', '🔙',
            '🔚', '🔛', '🔜', '🔝', '🛐', '⚛️', '🕉️', '✡️', '☸️', '☯️',
            '✝️', '☦️', '☪️', '☮️', '🕎', '🔯', '♈', '♉', '♊', '♋',
            '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓', '⛎', '🔀',
            '🔁', '🔂', '▶️', '⏩', '⏭️', '⏯️', '◀️', '⏪', '⏮️', '🔼',
            '⏫', '🔽', '⏬', '⏸️', '⏹️', '⏺️', '⏏️', '🎦', '🔅', '🔆',
            '📶', '📳', '📴', '♀️', '♂️', '⚕️', '♾️', '♻️', '⚜️', '🔱',
            '📛', '🔰', '⭕', '✅', '☑️', '✔️', '✖️', '❌', '❎', '➕',
            '➖', '➗', '➰', '➿', '〽️', '✳️', '✴️', '❇️', '‼️', '⁉️',
            '❓', '❔', '❕', '❗', '〰️', '©️', '®️', '™️', '#️⃣', '*️⃣',
            '0️⃣', '1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣',
            '🔟', '🔠', '🔡', '🔢', '🔣', '🔤', '🅰️', '🆎', '🅱️', '🆑',
            '🆒', '🆓', 'ℹ️', '🆔', 'Ⓜ️', '🆕', '🆖', '🅾️', '🆗', '🅿️',
            '🆘', '🆙', '🆚', '🈁', '🈂️', '🈷️', '🈶', '指', '🉐', '🈹',
            '🈚', '🈲', '🉑', '🈸', '🈴', '🈳', '㊗️', '㊙️', '🈺', '🈵',
            '🔴', '🟠', '🟡', '🟢', '🔵', '🟣', '🟤', '⚫', '⚪', '🟥',
            '🟧', '🟨', '🟩', '🟦', '🟪', '🟫', '⬛', '⬜', '◼️', '◻️',
            '◾', '◽', '▪️', '▫️', '🔶', '🔷', '🔸', '🔹', '🔺', '🔻',
            '💠', '🔘', '🔳', '🔲', '🏁', '🚩', '🎌', '🏴', '🏳️', '🏳️‍🌈',
            '🏳️‍⚧️', '🏴‍☠️', '🇦🇨', '🇦🇩', '🇦🇪', '🇦🇫', '🇦🇬', '🇦🇮', '🇦🇱', '🇦🇲', '🇦🇴',
            '🇦🇶', '🇦🇷', '🇦🇸', '🇦🇹', '🇦🇺', '🇦🇼', '🇦🇽', '🇦🇿', '🇧🇦', '🇧🇧',
            '🇧🇩', '🇧🇪', '🇧🇫', '🇧🇬', '🇧🇭', '🇧🇮', '🇧🇯', '🇧🇱', '🇧🇲', '🇧🇳',
            '🇧🇴', '🇧🇶', '🇧🇷', '🇧🇸', '🇧🇹', '🇧🇻', '🇧🇼', '🇧🇾', '🇧🇿', '🇨🇦',
            '🇨🇨', '🇨🇩', '🇨🇫', '🇨🇬', '🇨🇭', '🇨🇮', '🇨🇰', '🇨🇱', '🇨🇲', '🇨🇳',
            '🇨🇴', '🇨🇵', '🇨🇷', '🇨🇺', '🇨🇻', '🇨🇼', '🇨🇽', '🇨🇾', '🇨🇿', '🇩🇪',
            '🇩🇬', '🇩🇯', '🇩🇰', '🇩🇲', '🇩🇴', '🇩🇿', '🇪🇦', '🇪🇨', '🇪🇪', '🇪🇬',
            '🇪🇭', '🇪🇷', '🇪🇸', '🇪🇹', '🇪🇺', '🇫🇮', '🇫🇯', '🇫🇰', '🇫🇲', '🇫🇴',
            '🇫🇷', '🇬🇦', '🇬🇧', '🇬🇩', '🇬🇪', '🇬🇫', '🇬🇬', '🇬🇭', '🇬🇮', '🇬🇱',
            '🇬🇲', '🇬🇳', '🇬🇵', '🇬🇶', '🇬🇷', '🇬🇸', '🇬🇹', '🇬🇺', '🇬🇼', '🇬🇾',
            '🇭🇰', '🇭🇲', '🇭🇳', '🇭🇷', '🇭🇹', '🇭🇺', '🇮🇨', '🇮🇩', '🇮🇪', '🇮🇱',
            '🇮🇲', '🇮🇳', '🇮🇴', '🇮🇶', '🇮🇷', '🇮🇸', '🇮🇹', '🇯🇪', '🇯🇲', '🇯🇴',
            '🇯🇵', '🇰🇪', '🇰🇬', '🇰🇭', '🇰🇮', '🇰🇲', '🇰🇳', '🇰🇵', '🇰🇷', '🇰🇼',
            '🇰🇾', '🇰🇿', '🇱🇦', '🇱🇧', '🇱🇨', '🇱🇮', '🇱🇰', '🇱🇷', '🇱🇸', '🇱🇹',
            '🇱🇺', '🇱🇻', '🇱🇾', '🇲🇦', '🇲🇨', '🇲🇩', '🇲🇪', '🇲🇫', '🇲🇬', '🇲🇭',
            '🇲🇰', '🇲🇱', '🇲🇲', '🇲🇳', '🇲🇴', '🇲🇵', '🇲🇶', '🇲🇷', '🇲🇸', '🇲🇹',
            '🇲🇺', '🇲🇻', '🇲🇼', '🇲🇽', '🇲🇾', '🇲🇿', '🇳🇦', '🇳🇨', '🇳🇪', '🇳🇫',
            '🇳🇬', '🇳🇮', '🇳🇱', '🇳🇴', '🇳🇵', '🇳🇷', '🇳🇺', '🇳🇿', '🇴🇲', '🇵🇦',
            '🇵🇪', '🇵🇫', '🇵🇬', '🇵🇭', '🇵🇰', '🇵🇱', '🇵🇲', '🇵🇳', '🇵🇷', '🇵🇸',
            '🇵🇹', '🇵🇼', '🇵🇾', '🇶🇦', '🇷🇪', '🇷🇴', '🇷🇸', '🇷🇺', '🇷🇼', '🇸🇦',
            '🇸🇧', '🇸🇨', '🇸🇩', '🇸🇪', '🇸🇬', '🇸🇭', '🇸🇮', '🇸🇯', '🇸🇰', '🇸🇱',
            '🇸🇲', '🇸🇳', '🇸🇴', '🇸🇷', '🇸🇸', '🇸🇹', '🇸🇻', '🇸🇽', '🇸🇾', '🇸🇿',
            '🇹🇦', '🇹🇨', '🇹🇩', '🇹🇫', '🇹🇬', '🇹🇭', '🇹🇯', '🇹🇰', '🇹🇱', '🇹🇲',
            '🇹🇳', '🇹🇴', '🇹🇷', '🇹🇹', '🇹🇻', '🇹🇼', '🇹🇿', '🇺🇦', '🇺🇬', '🇺🇲',
            '🇺🇳', '🇺🇸', '🇺🇾', '🇺🇿', '🇻🇦', '🇻🇨', '🇻🇪', '🇻🇬', '🇻🇮', '🇻🇳',
            '🇻🇺', '🇼🇫', '🇼🇸', '🇽🇰', '🇾🇪', '🇾🇹', '🇿🇦', '🇿🇲', '🇿🇼', '🏴󠁧󠁢󠁥󠁮󠁧󠁿',
            '🏴󠁧󠁢󠁳󠁣󠁴󠁿', '🏴󠁧󠁢󠁷󠁬󠁳󠁿'
        ]
    },
    computed: {
        refreshText() {
            if (this.refreshing) return '刷新中...';
            if (this.refreshTranslate >= this.refreshThreshold) return '释放立即刷新';
            return '下拉刷新';
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }
        this.loadMoods();
        window.addEventListener('scroll', this.handleScroll);
    },
    beforeDestroy() {
        window.removeEventListener('scroll', this.handleScroll);
    },
    methods: {
        switchTab(tab) {
            this.currentTab = tab;
            this.isViewingUser = false;
            this.visitedUserId = null;
            if (tab === 'all' || tab === 'my') {
                this.loadMoods();
            }
        },

        goToFriends() {
            window.location.href = '/mobile/friends/index';
        },

        goToProfile() {
            window.location.href = `/mobile/user/index?userid=${this.currentUser.id}`;
        },

        goToTasks() {
            window.location.href = '/mobile/tasks/index';
        },

        goToMessages() {
            window.location.href = '/mobile/messages/index';
        },

        goToPublish() {
            this.showPublishModal = true;
        },

        async viewUserProfile(userId) {
            window.location.href = `/mobile/user/visit?userid=${userId}`;
        },

        async loadVisitedUser(userId) {
            this.loading = true;
            try {
                const [statsResponse, moodsResponse] = await Promise.all([
                    fetch(`/user/stats/${userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mobile/mood/listmood?userid=${userId}&page=1&pageSize=${this.pageSize}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const statsResult = await statsResponse.json();
                const moodsResult = await moodsResponse.json();

                if (statsResult.code === 0) {
                    this.profileStats = {
                        moods_count: statsResult.data.moods_count || 0,
                        followers_count: statsResult.data.followers_count || 0,
                        following_count: statsResult.data.following_count || 0
                    };
                }

                if (moodsResult.code === 0) {
                    this.profileMoods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }
            } catch (error) {
                console.error('加载用户信息失败:', error);
                window.showNotification('加载用户信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        backToAll() {
            this.isViewingUser = false;
            this.visitedUserId = null;
            this.currentTab = 'all';
            this.loadMoods();
        },

        async loadMoods() {
            this.loading = true;
            try {
                const params = {
                    page: 1,
                    pageSize: this.pageSize
                };

                if (this.currentTab === 'my') {
                    params.userid = this.currentUser.id;
                }

                const response = await fetch(`/mobile/mood/listmood?${new URLSearchParams(params)}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.moods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.hasMore = result.data.has_more;
                    this.currentPage = 1;
                    
                    for (const mood of this.moods) {
                        try {
                            await fetch(`/mobile/mood/insertviews/${mood.id}`, {
                                method: 'POST',
                                headers: {
                                    'Authorization': `Bearer ${this.token}`
                                }
                            });
                        } catch (error) {
                            console.error('增加浏览数失败:', error);
                        }
                    }
                }
            } catch (error) {
                console.error('加载动态失败:', error);
                window.showNotification('加载动态失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadUnreadMessageCount() {
            try {
                const response = await fetch('/mobile/messages/unread', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const result = await response.json();
                if (result.code === 0) {
                    this.unreadMessageCount = result.data.unread_count;
                }
            } catch (error) {
                console.error('加载未读消息数量失败:', error);
            }
        },

        handleTouchStart(e) {
            this.refreshStartY = e.touches[0].clientY;
        },

        handleTouchMove(e) {
            if (this.refreshing) return;
            
            const currentY = e.touches[0].clientY;
            const diff = currentY - this.refreshStartY;
            
            if (diff > 0) {
                this.refreshTranslate = Math.min(diff * 0.5, 100);
            }
        },

        async handleTouchEnd() {
            if (this.refreshing) return;
            
            if (this.refreshTranslate >= this.refreshThreshold) {
                this.refreshTranslate = this.refreshThreshold;
                await this.refreshMoods();
            } else {
                this.refreshTranslate = 0;
            }
        },

        async refreshMoods() {
            this.refreshing = true;
            try {
                await this.loadMoods();
                window.showNotification('刷新成功', 'success');
            } catch (error) {
                console.error('刷新失败:', error);
                window.showNotification('刷新失败', 'error');
            } finally {
                this.refreshing = false;
                this.refreshTranslate = 0;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;

            this.loadingMore = true;
            try {
                const params = {
                    page: this.currentPage + 1,
                    pageSize: this.pageSize
                };

                if (this.currentTab === 'my') {
                    params.userid = this.currentUser.id;
                }

                const response = await fetch(`/mobile/mood/listmood?${new URLSearchParams(params)}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    const newMoods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.moods = [...this.moods, ...newMoods];
                    this.hasMore = result.data.has_more;
                    this.currentPage++;
                    
                    for (const mood of newMoods) {
                        try {
                            await fetch(`/mobile/mood/insertviews/${mood.id}`, {
                                method: 'POST',
                                headers: {
                                    'Authorization': `Bearer ${this.token}`
                                }
                            });
                        } catch (error) {
                            console.error('增加浏览数失败:', error);
                        }
                    }
                }
            } catch (error) {
                console.error('加载更多失败:', error);
                window.showNotification('加载更多失败', 'error');
            } finally {
                this.loadingMore = false;
            }
        },

        async loadFriends() {
            this.loading = true;
            try {
                const response = await fetch('/mobile/friends/list', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friends = result.data || [];
                }
            } catch (error) {
                console.error('加载好友失败:', error);
                window.showNotification('加载好友失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadProfile() {
            this.loading = true;
            try {
                const [statsResponse, moodsResponse] = await Promise.all([
                    fetch(`/mobile/user/stats/${this.currentUser.id}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mobile/mood/listmood?userid=${this.currentUser.id}&page=1&pageSize=${this.pageSize}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const statsResult = await statsResponse.json();
                const moodsResult = await moodsResponse.json();

                if (statsResult.code === 0) {
                    this.profileStats = {
                        moods_count: statsResult.data.moods_count || 0,
                        followers_count: statsResult.data.followers_count || 0,
                        following_count: statsResult.data.following_count || 0
                    };
                }

                if (moodsResult.code === 0) {
                    this.profileMoods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }
            } catch (error) {
                console.error('加载个人信息失败:', error);
                window.showNotification('加载个人信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadProfileMoods() {
            try {
                const response = await fetch(`/mobile/mood/listmood?userid=${this.currentUser.id}&page=1&pageSize=${this.pageSize}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.profileMoods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    
                    for (const mood of this.profileMoods) {
                        try {
                            await fetch(`/mobile/mood/insertviews/${mood.id}`, {
                                method: 'POST',
                                headers: {
                                    'Authorization': `Bearer ${this.token}`
                                }
                            });
                        } catch (error) {
                            console.error('增加浏览数失败:', error);
                        }
                    }
                }
            } catch (error) {
                console.error('加载个人动态失败:', error);
            }
        },

        formatTime(timeString) {
            if (!timeString) return '';
            const date = new Date(timeString);
            const now = new Date();
            const diff = now - date;

            const minute = 60 * 1000;
            const hour = 60 * minute;
            const day = 24 * hour;

            if (diff < minute) {
                return '刚刚';
            } else if (diff < hour) {
                return `${Math.floor(diff / minute)}分钟前`;
            } else if (diff < day) {
                return `${Math.floor(diff / hour)}小时前`;
            } else if (diff < 7 * day) {
                return `${Math.floor(diff / day)}天前`;
            } else {
                return date.toLocaleDateString('zh-CN');
            }
        },

        async publishMood() {
            if (!this.publishForm.content.trim()) {
                window.showNotification('请输入动态内容', 'error');
                return;
            }

            this.publishing = true;
            this.uploadProgress = 0;

            try {
                const formData = new FormData();
                formData.append('content', this.publishForm.content);
                formData.append('location', this.publishForm.location);
                formData.append('visibility', this.publishForm.visibility);

                if (this.publishForm.images && this.publishForm.images.length > 0) {
                    formData.append('uploaded_images', JSON.stringify(this.publishForm.images));
                }

                const response = await fetch('/mobile/mood/insertmood', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    const newMood = {
                        ...result.data,
                        showComments: false,
                        newComment: '',
                        isNew: true,
                        is_liked: false,
                        likes: 0,
                        comments_count: 0,
                        views: 0
                    };
                    
                    this.moods.unshift(newMood);
                    window.showNotification('发布成功', 'success');
                    this.showPublishModal = false;
                    this.resetPublishForm();
                    
                    setTimeout(() => {
                        newMood.isNew = false;
                    }, 3000);
                } else {
                    window.showNotification(result.message || '发布失败', 'error');
                }
            } catch (error) {
                console.error('发布动态失败:', error);
                window.showNotification('发布动态失败', 'error');
            } finally {
                this.publishing = false;
                this.uploadProgress = 0;
            }
        },

        async toggleLike(mood) {
            try {
                const url = mood.is_liked ? `/mobile/mood/deletelike/${mood.id}` : `/mobile/mood/insertlike/${mood.id}`;
                const method = mood.is_liked ? 'DELETE' : 'POST';

                const response = await fetch(url, {
                    method: method,
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.is_liked = !mood.is_liked;
                    mood.likes_count = mood.is_liked ? (mood.likes_count || 0) + 1 : Math.max(0, (mood.likes_count || 0) - 1);
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('点赞失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        showComments(mood) {
            mood.showComments = !mood.showComments;
            if (mood.showComments) {
                this.loadComments(mood);
            }
        },

        async loadComments(mood) {
            try {
                this.$set(mood, 'loadingComments', true);
                const response = await fetch(`/mobile/mood/listcomment/${mood.id}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.$set(mood, 'comments', result.data.comments || []);
                    this.$set(mood, 'comments_count', result.data.comments_count || result.data.total || 0);
                }
            } catch (error) {
                console.error('加载评论失败:', error);
            } finally {
                this.$set(mood, 'loadingComments', false);
            }
        },

        async addComment(mood) {
            if (!mood.newComment.trim()) {
                return;
            }

            try {
                const requestData = {
                    content: mood.newComment
                };

                if (mood.replyingTo) {
                    requestData.reply_to = mood.replyingTo.id;
                }

                const response = await fetch(`/mobile/mood/insertcomment/${mood.id}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify(requestData)
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.newComment = '';
                    mood.replyingTo = null;
                    mood.comments_count = (mood.comments_count || 0) + 1;
                    await this.loadComments(mood);
                    window.showNotification('评论成功', 'success');
                } else {
                    window.showNotification(result.message || '评论失败', 'error');
                }
            } catch (error) {
                console.error('评论失败:', error);
                window.showNotification('评论失败', 'error');
            }
        },

        async deleteComment(moodId, commentId) {
            const confirmed = await window.confirmDialog('确定要删除这条评论吗？');
            if (!confirmed) return;
            
            try {
                const response = await fetch(`/mobile/mood/deletecomment/${commentId}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    const mood = this.moods.find(m => m.id === moodId) || this.profileMoods.find(m => m.id === moodId);
                    if (mood) {
                        mood.comments = mood.comments.filter(c => c.id !== commentId);
                        mood.comments_count = Math.max(0, (mood.comments_count || 0) - 1);
                    }
                    window.showNotification('删除成功', 'success');
                } else {
                    window.showNotification(result.message || '删除失败', 'error');
                }
            } catch (error) {
                console.error('删除评论失败:', error);
                window.showNotification('删除失败', 'error');
            }
        },

        replyComment(mood, comment) {
            mood.replyingTo = comment;
            mood.newComment = '';
        },

        cancelReply(mood) {
            mood.replyingTo = null;
            mood.newComment = '';
        },

        async toggleCommentLike(moodId, comment) {
            try {
                const response = await fetch(`/mobile/mood/insertcommentlike/${comment.id}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    comment.is_liked = !comment.is_liked;
                    comment.likes = comment.is_liked ? (comment.likes || 0) + 1 : Math.max(0, (comment.likes || 0) - 1);
                }
            } catch (error) {
                console.error('点赞评论失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        async deleteMood(mood) {
            const confirmed = await window.confirmDialog('确定要删除这条动态吗？');
            if (!confirmed) return;
            
            mood.isDeleting = true;
            try {
                const response = await fetch(`/mobile/mood/deletemood/${mood.id}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    setTimeout(() => {
                        this.moods = this.moods.filter(m => m.id !== mood.id);
                        this.profileMoods = this.profileMoods.filter(m => m.id !== mood.id);
                        window.showNotification('删除成功', 'success');
                    }, 300);
                } else {
                    mood.isDeleting = false;
                    window.showNotification(result.message || '删除失败', 'error');
                }
            } catch (error) {
                console.error('删除动态失败:', error);
                mood.isDeleting = false;
                window.showNotification('删除失败', 'error');
            }
        },

        removeImage(index) {
            this.publishForm.images.splice(index, 1);
        },

        previewImage(images, index) {
            this.previewImages = images;
            this.currentImageIndex = index;
            this.showImagePreview = true;
        },

        closeImagePreview() {
            this.showImagePreview = false;
        },

        prevImage() {
            if (this.currentImageIndex > 0) {
                this.currentImageIndex--;
            }
        },

        nextImage() {
            if (this.currentImageIndex < this.previewImages.length - 1) {
                this.currentImageIndex++;
            }
        },

        toggleZoom() {
            this.imageScale = this.imageScale === 1 ? 2 : 1;
        },

        handleImageTouchStart(e) {
            if (e.touches.length === 2) {
                this.imageTouchDistance = Math.hypot(
                    e.touches[0].clientX - e.touches[1].clientX,
                    e.touches[0].clientY - e.touches[1].clientY
                );
            } else {
                this.imageTouchStartX = e.touches[0].clientX;
                this.imageTouchStartY = e.touches[0].clientY;
            }
        },

        handleImageTouchMove(e) {
            e.preventDefault();
        },

        handleImageTouchEnd(e) {
            if (e.changedTouches.length === 2) {
                const newDistance = Math.hypot(
                    e.changedTouches[0].clientX - e.changedTouches[1].clientX,
                    e.changedTouches[0].clientY - e.changedTouches[1].clientY
                );
                
                if (newDistance > this.imageTouchDistance) {
                    this.imageScale = Math.min(this.imageScale * 1.1, 3);
                } else if (newDistance < this.imageTouchDistance) {
                    this.imageScale = Math.max(this.imageScale * 0.9, 1);
                }
            }
        },

        async saveImage() {
            try {
                const response = await fetch(this.previewImages[this.currentImageIndex]);
                const blob = await response.blob();
                const url = URL.createObjectURL(blob);
                
                const link = document.createElement('a');
                link.href = url;
                link.download = `image_${Date.now()}.jpg`;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                URL.revokeObjectURL(url);
                
                window.showNotification('图片已保存', 'success');
            } catch (error) {
                console.error('保存图片失败:', error);
                window.showNotification('保存失败', 'error');
            }
        },

        closeImagePreview() {
            this.showImagePreview = false;
            this.imageScale = 1;
        },

        viewUserProfile(userId) {
            window.location.href = `/mobile/user/visit?userid=${userId}`;
        },

        resetPublishForm() {
            this.publishForm = {
                content: '',
                location: '',
                visibility: 'public',
                images: []
            };
            this.showEmojiPicker = false;
        },

        toggleEmojiPicker() {
            this.showEmojiPicker = !this.showEmojiPicker;
        },

        insertEmoji(emoji) {
            const isEditing = this.showEditMoodModal;
            const form = isEditing ? this.editMoodForm : this.publishForm;
            const textarea = isEditing ? 
                document.querySelector('.modal-content .form-textarea') :
                document.querySelector('.modal-content .form-textarea');
            
            if (textarea) {
                const start = textarea.selectionStart;
                const end = textarea.selectionEnd;
                const text = form.content;
                const before = text.substring(0, start);
                const after = text.substring(end, text.length);
                
                form.content = before + emoji + after;
                
                this.$nextTick(() => {
                    textarea.selectionStart = textarea.selectionEnd = start + emoji.length;
                    textarea.focus();
                });
            } else {
                form.content += emoji;
            }
            
            this.showEmojiPicker = false;
        },

        async openFriendPicker() {
            this.showFriendPicker = true;
            this.loadingFriends = true;
            try {
                const response = await fetch('/mobile/friends/listfriend?page=1&pageSize=100', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const result = await response.json();
                if (result.code === 0) {
                    this.friends = result.data.friends || [];
                }
            } catch (error) {
                console.error('加载好友列表失败:', error);
                window.showNotification('加载好友列表失败', 'error');
            } finally {
                this.loadingFriends = false;
            }
        },

        closeFriendPicker() {
            this.showFriendPicker = false;
        },

        async selectFriend(friend) {
            const isEditing = this.showEditMoodModal;
            const form = isEditing ? this.editMoodForm : this.publishForm;
            const textarea = isEditing ? 
                document.querySelector('.modal-content .form-textarea') :
                document.querySelector('.modal-content .form-textarea');
            
            if (textarea) {
                const start = textarea.selectionStart;
                const end = textarea.selectionEnd;
                const text = form.content;
                const before = text.substring(0, start);
                const after = text.substring(end, text.length);
                
                form.content = before + `@${friend.username} ` + after;
                
                this.$nextTick(() => {
                    textarea.selectionStart = textarea.selectionEnd = start + friend.username.length + 2;
                    textarea.focus();
                });
            } else {
                form.content += `@${friend.username} `;
            }
            
            this.showFriendPicker = false;
            
            try {
                const messageData = {
                    sender_id: this.currentUser.id,
                    receiver_id: friend.id,
                    content: `${this.currentUser.username} 在动态中提到了你`,
                    is_read: 0,
                    is_deleted_by_sender: 0,
                    is_deleted_by_receiver: 0,
                    created_at: new Date().toISOString()
                };
                
                const response = await fetch('/mobile/messages/insertmessage', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify(messageData)
                });
                
                const result = await response.json();
                if (result.code !== 0) {
                    console.error('发送站内信失败:', result.message);
                }
            } catch (error) {
                console.error('发送站内信失败:', error);
            }
        },

        async logout() {
            const confirmed = await window.confirmDialog('确定要退出登录吗？');
            if (confirmed) {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/mobile/auth/signup';
            }
        },

        async handleAvatarUpload(event) {
            const file = event.target.files[0];
            if (!file) return;

            if (!file.type.startsWith('image/')) {
                window.showNotification('请选择图片文件', 'error');
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                window.showNotification('图片大小不能超过5MB', 'error');
                return;
            }

            try {
                const formData = new FormData();
                formData.append('avatar', file);

                const response = await fetch('/user/avatar', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.currentUser.avatar = result.data.url;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('头像上传成功', 'success');
                    this.showAvatarUpload = false;
                } else {
                    window.showNotification(result.message || '上传失败', 'error');
                }
            } catch (error) {
                console.error('头像上传失败:', error);
                window.showNotification('头像上传失败', 'error');
            }
        },

        openEditProfile() {
            this.editProfileForm = {
                username: this.currentUser.username,
                email: this.currentUser.email,
                bio: this.currentUser.bio || '',
                location: this.currentUser.location || ''
            };
            this.showEditProfile = true;
        },

        async saveProfile() {
            if (!this.editProfileForm.username.trim()) {
                window.showNotification('用户名不能为空', 'error');
                return;
            }

            if (!this.editProfileForm.email.trim()) {
                window.showNotification('邮箱不能为空', 'error');
                return;
            }

            try {
                const response = await fetch('/user/profile', {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify(this.editProfileForm)
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.currentUser.username = this.editProfileForm.username;
                    this.currentUser.email = this.editProfileForm.email;
                    this.currentUser.bio = this.editProfileForm.bio;
                    this.currentUser.location = this.editProfileForm.location;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('保存成功', 'success');
                    this.showEditProfile = false;
                } else {
                    window.showNotification(result.message || '保存失败', 'error');
                }
            } catch (error) {
                console.error('保存个人资料失败:', error);
                window.showNotification('保存失败', 'error');
            }
        },

        async sendMessage() {
            if (!this.messageForm.content.trim()) {
                window.showNotification('请输入消息内容', 'error');
                return;
            }

            try {
                const response = await fetch('/messages/send', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        receiver_id: this.visitedUserId,
                        content: this.messageForm.content
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('发送成功', 'success');
                    this.messageForm.content = '';
                    this.showMessageModal = false;
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送私信失败:', error);
                window.showNotification('发送失败', 'error');
            }
        },

        handleScroll() {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            const windowHeight = window.innerHeight;
            const documentHeight = document.documentElement.scrollHeight;

            if (scrollTop + windowHeight >= documentHeight - 200 && !this.loading && !this.loadingMore && this.hasMore) {
                this.loadMore();
            }
        },

        showMoodMenu(mood) {
            this.selectedMood = mood;
            this.showMoodMenuModal = true;
        },

        editMood(mood) {
            this.editMoodForm = {
                id: mood.id,
                content: mood.content,
                location: mood.location || '',
                visibility: mood.visibility || 'public'
            };
            this.showEditMoodModal = true;
            this.showMoodMenuModal = false;
        },

        async updateMood() {
            if (!this.editMoodForm.content.trim()) {
                window.showNotification('请输入动态内容', 'error');
                return;
            }

            try {
                const response = await fetch(`/mobile/mood/updatemood/${this.editMoodForm.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        content: this.editMoodForm.content,
                        location: this.editMoodForm.location,
                        visibility: this.editMoodForm.visibility
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    const moodIndex = this.moods.findIndex(m => m.id === this.editMoodForm.id);
                    if (moodIndex !== -1) {
                        this.moods[moodIndex] = {
                            ...this.moods[moodIndex],
                            content: this.editMoodForm.content,
                            location: this.editMoodForm.location,
                            visibility: this.editMoodForm.visibility
                        };
                    }
                    window.showNotification('更新成功', 'success');
                    this.showEditMoodModal = false;
                } else {
                    window.showNotification(result.message || '更新失败', 'error');
                }
            } catch (error) {
                console.error('更新动态失败:', error);
                window.showNotification('更新失败', 'error');
            }
        },

        shareMood(mood) {
            if (navigator.share) {
                navigator.share({
                    title: mood.username + '的动态',
                    text: mood.content,
                    url: window.location.origin + '/mobile/mood/detail?id=' + mood.id
                }).catch(() => {
                    this.copyShareLink(mood);
                });
            } else {
                this.copyShareLink(mood);
            }
        },

        copyShareLink(mood) {
            const link = window.location.origin + '/mobile/mood/detail?id=' + mood.id;
            navigator.clipboard.writeText(link).then(() => {
                window.showNotification('链接已复制', 'success');
            }).catch(() => {
                window.showNotification('复制失败', 'error');
            });
        },

        reportMood(mood) {
            this.selectedMood = mood;
            this.showReportModal = true;
        },

        async submitReport() {
            if (!this.reportForm.reason) {
                window.showNotification('请选择举报原因', 'error');
                return;
            }

            try {
                const response = await fetch('/mobile/mood/insertreport', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        mood_id: this.selectedMood.id,
                        reason: this.reportForm.reason,
                        description: this.reportForm.description
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('举报成功', 'success');
                    this.showReportModal = false;
                    this.reportForm = { reason: '', description: '' };
                } else {
                    window.showNotification(result.message || '举报失败', 'error');
                }
            } catch (error) {
                console.error('举报失败:', error);
                window.showNotification('举报失败', 'error');
            }
        },

        async compressImage(file) {
            return new Promise((resolve) => {
                const reader = new FileReader();
                reader.readAsDataURL(file);
                reader.onload = (event) => {
                    const img = new Image();
                    img.src = event.target.result;
                    img.onload = () => {
                        const canvas = document.createElement('canvas');
                        const ctx = canvas.getContext('2d');
                        
                        const maxWidth = 1920;
                        const maxHeight = 1080;
                        let width = img.width;
                        let height = img.height;

                        if (width > maxWidth || height > maxHeight) {
                            const ratio = Math.min(maxWidth / width, maxHeight / height);
                            width = width * ratio;
                            height = height * ratio;
                        }

                        canvas.width = width;
                        canvas.height = height;
                        ctx.drawImage(img, 0, 0, width, height);

                        canvas.toBlob((blob) => {
                            resolve(new File([blob], file.name, { type: 'image/jpeg' }));
                        }, 'image/jpeg', 0.8);
                    };
                };
            });
        },

        async handleImageUpload(event) {
            const files = Array.from(event.target.files);
            if (files.length === 0) return;

            if (this.publishForm.images.length + files.length > 9) {
                window.showNotification('最多上传9张图片', 'error');
                return;
            }

            for (const file of files) {
                if (!file.type.startsWith('image/')) {
                    window.showNotification('请选择图片文件', 'error');
                    continue;
                }

                if (file.size > 5 * 1024 * 1024) {
                    window.showNotification('图片大小不能超过5MB', 'error');
                    continue;
                }

                try {
                    const compressedFile = await this.compressImage(file);
                    
                    const formData = new FormData();
                    formData.append('images', compressedFile);

                    const xhr = new XMLHttpRequest();
                    xhr.open('POST', '/mobile/mood/insertimage', true);
                    xhr.setRequestHeader('Authorization', `Bearer ${this.token}`);

                    xhr.upload.onprogress = (event) => {
                        if (event.lengthComputable) {
                            const progress = Math.round((event.loaded / event.total) * 100);
                            this.uploadProgress = progress;
                        }
                    };

                    xhr.onload = () => {
                        if (xhr.status === 200) {
                            const result = JSON.parse(xhr.responseText);
                            if (result.code === 0 && result.data && result.data.urls) {
                                this.publishForm.images.push(...result.data.urls);
                            } else {
                                window.showNotification('图片上传失败', 'error');
                            }
                        } else {
                            window.showNotification('图片上传失败', 'error');
                        }
                    };

                    xhr.onerror = () => {
                        window.showNotification('图片上传失败', 'error');
                    };

                    xhr.send(formData);
                } catch (error) {
                    console.error('图片上传失败:', error);
                    window.showNotification('图片上传失败', 'error');
                }
            }
        },

        searchByTopic(topic) {
            window.location.href = `/mobile/mood/index?topic=${encodeURIComponent(topic)}`;
        },

        viewUserProfile(userId) {
            window.location.href = `/mobile/user/visit?userid=${userId}`;
        }
    }
});