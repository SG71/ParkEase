<template>
  <div class="register-page">
    <div class="left-panel">
      <div class="left-inner">
        <a href="/" class="back-link">← Back to Home</a>
        <div class="brand">Park<span>Ease</span></div>
        <h2 class="panel-title">Join the smarter<br /><em>parking network.</em></h2>
        <ul class="perks">
          <li v-for="p in perks" :key="p">{{ p }}</li>
        </ul>
        <div class="panel-badge">
          <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="60" cy="60" r="58" stroke="var(--accent)" stroke-width="1" stroke-dasharray="5 4"/>
            <text x="60" y="55" text-anchor="middle" fill="var(--accent)" font-size="10" letter-spacing="3" font-family="serif">PARK</text>
            <text x="60" y="72" text-anchor="middle" fill="var(--accent)" font-size="10" letter-spacing="3" font-family="serif">EASE</text>
          </svg>
        </div>
      </div>
    </div>

    <div class="right-panel">
      <div class="form-wrap">
        <h1 class="form-title">Create Account</h1>
        <p class="form-sub">Fill in your details to get started.</p>

        <!-- Success banner -->
        <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>
        <!-- Global error -->
        <div v-if="globalError" class="alert alert-error">{{ globalError }}</div>

        <div class="form-grid">

          <!-- Name -->
          <div class="field full">
            <label>Full Name</label>
            <input v-model="form.name" type="text" placeholder="John Doe" :class="{ invalid: errors.name }" />
            <span class="err" v-if="errors.name">{{ errors.name }}</span>
          </div>

          <!-- Email -->
          <div class="field full">
            <label>Email Address</label>
            <input v-model="form.email" type="email" placeholder="john@example.com" :class="{ invalid: errors.email }" />
            <span class="err" v-if="errors.email">{{ errors.email }}</span>
          </div>

          <!-- Password -->
          <div class="field full">
            <label>Password</label>
            <div class="input-wrap">
              <input v-model="form.password" :type="showPwd ? 'text' : 'password'" placeholder="Min 6 chars, strong password" :class="{ invalid: errors.password }" />
              <button type="button" class="toggle-pwd" @click="showPwd = !showPwd">{{ showPwd ? '🙈' : '👁️' }}</button>
            </div>
            <div v-if="errors.password" class="err">
              <span v-if="typeof errors.password === 'string'">{{ errors.password }}</span>
              <span v-else>
                {{ errors.password.message }}
                <ul v-if="errors.password.suggestions?.length">
                  <li v-for="s in errors.password.suggestions" :key="s">{{ s }}</li>
                </ul>
              </span>
            </div>
          </div>

          <!-- Phone -->
          <div class="field half">
            <label>Phone Number</label>
            <input v-model="form.phone_no" type="tel" placeholder="+1 555 000 0000" :class="{ invalid: errors.phone_no }" />
            <span class="err" v-if="errors.phone_no">{{ errors.phone_no }}</span>
          </div>

          <!-- User Type -->
          <div class="field half">
            <label>Account Type</label>
            <select v-model="form.user_type" :class="{ invalid: errors.user_type }">
              <option value="" disabled>Select type</option>
              <option value="U">Parking User</option>
              <option value="M">Parking Merchant</option>
            </select>
            <span class="err" v-if="errors.user_type">{{ errors.user_type }}</span>
          </div>

          <!-- Country -->
          <div class="field half">
            <label>Country</label>
            <div class="country-wrap">
              <input
                v-model="countrySearch"
                type="text"
                placeholder="Search country…"
                :class="{ invalid: errors.country }"
                @focus="countryOpen = true"
                @input="countryOpen = true"
                @blur="onCountryBlur"
                autocomplete="off"
              />
              <ul v-if="countryOpen && filteredCountries.length" class="country-dropdown">
                <li
                  v-for="c in filteredCountries"
                  :key="c.code"
                  @mousedown.prevent="selectCountry(c)"
                >
                  <span class="cflag">{{ c.flag }}</span> {{ c.name }}
                </li>
              </ul>
              <ul v-if="countryOpen && countrySearch && !filteredCountries.length" class="country-dropdown">
                <li class="no-result">No country found</li>
              </ul>
            </div>
            <span class="err" v-if="errors.country">{{ errors.country }}</span>
          </div>

          <!-- State -->
          <div class="field half">
            <label>State / Province</label>
            <input v-model="form.state" type="text" placeholder="e.g. California" :class="{ invalid: errors.state }" />
            <span class="err" v-if="errors.state">{{ errors.state }}</span>
          </div>

          <!-- City -->
          <div class="field half">
            <label>City</label>
            <input v-model="form.city" type="text" placeholder="e.g. Los Angeles" :class="{ invalid: errors.city }" />
            <span class="err" v-if="errors.city">{{ errors.city }}</span>
          </div>

          <!-- Pincode -->
          <div class="field half">
            <label>Postal / ZIP Code</label>
            <input v-model="form.pincode" type="text" placeholder="e.g. 90001" :class="{ invalid: errors.pincode }" />
            <span class="err" v-if="errors.pincode">{{ errors.pincode }}</span>
          </div>

          <!-- Address -->
          <div class="field full">
            <label>Full Address</label>
            <input v-model="form.address" type="text" placeholder="Street, Area, Landmark" :class="{ invalid: errors.address }" />
            <span class="err" v-if="errors.address">{{ errors.address }}</span>
          </div>

          <!-- Location permission -->
          <div class="field full location-row">
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.location_permission_granted" @change="handleLocationToggle" />
              <span>Share my current GPS location</span>
            </label>
            <span class="location-hint" v-if="locationStatus">{{ locationStatus }}</span>
            <span class="err" v-if="errors.location">{{ errors.location }}</span>
          </div>

          <!-- Hidden lat/lng (populated by geolocation API) -->
          <input type="hidden" v-model="form.latitude" />
          <input type="hidden" v-model="form.longitude" />

        </div>

        <button class="submit-btn" @click="submitForm" :disabled="loading">
          <span v-if="!loading">Create Account →</span>
          <span v-else class="spinner"></span>
        </button>

        <p class="login-link">Already have an account? <a href="/login">Sign in</a></p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { API_BASE_URL } from '@/services/api'

const API_URL = `${API_BASE_URL}/auth/registration`

// ── Country list (name + ISO flag emoji) ──
const COUNTRIES = [
  { code: 'AF', name: 'Afghanistan', flag: '🇦🇫' },
  { code: 'AL', name: 'Albania', flag: '🇦🇱' },
  { code: 'DZ', name: 'Algeria', flag: '🇩🇿' },
  { code: 'AD', name: 'Andorra', flag: '🇦🇩' },
  { code: 'AO', name: 'Angola', flag: '🇦🇴' },
  { code: 'AG', name: 'Antigua and Barbuda', flag: '🇦🇬' },
  { code: 'AR', name: 'Argentina', flag: '🇦🇷' },
  { code: 'AM', name: 'Armenia', flag: '🇦🇲' },
  { code: 'AU', name: 'Australia', flag: '🇦🇺' },
  { code: 'AT', name: 'Austria', flag: '🇦🇹' },
  { code: 'AZ', name: 'Azerbaijan', flag: '🇦🇿' },
  { code: 'BS', name: 'Bahamas', flag: '🇧🇸' },
  { code: 'BH', name: 'Bahrain', flag: '🇧🇭' },
  { code: 'BD', name: 'Bangladesh', flag: '🇧🇩' },
  { code: 'BB', name: 'Barbados', flag: '🇧🇧' },
  { code: 'BY', name: 'Belarus', flag: '🇧🇾' },
  { code: 'BE', name: 'Belgium', flag: '🇧🇪' },
  { code: 'BZ', name: 'Belize', flag: '🇧🇿' },
  { code: 'BJ', name: 'Benin', flag: '🇧🇯' },
  { code: 'BT', name: 'Bhutan', flag: '🇧🇹' },
  { code: 'BO', name: 'Bolivia', flag: '🇧🇴' },
  { code: 'BA', name: 'Bosnia and Herzegovina', flag: '🇧🇦' },
  { code: 'BW', name: 'Botswana', flag: '🇧🇼' },
  { code: 'BR', name: 'Brazil', flag: '🇧🇷' },
  { code: 'BN', name: 'Brunei', flag: '🇧🇳' },
  { code: 'BG', name: 'Bulgaria', flag: '🇧🇬' },
  { code: 'BF', name: 'Burkina Faso', flag: '🇧🇫' },
  { code: 'BI', name: 'Burundi', flag: '🇧🇮' },
  { code: 'CV', name: 'Cabo Verde', flag: '🇨🇻' },
  { code: 'KH', name: 'Cambodia', flag: '🇰🇭' },
  { code: 'CM', name: 'Cameroon', flag: '🇨🇲' },
  { code: 'CA', name: 'Canada', flag: '🇨🇦' },
  { code: 'CF', name: 'Central African Republic', flag: '🇨🇫' },
  { code: 'TD', name: 'Chad', flag: '🇹🇩' },
  { code: 'CL', name: 'Chile', flag: '🇨🇱' },
  { code: 'CN', name: 'China', flag: '🇨🇳' },
  { code: 'CO', name: 'Colombia', flag: '🇨🇴' },
  { code: 'KM', name: 'Comoros', flag: '🇰🇲' },
  { code: 'CG', name: 'Congo', flag: '🇨🇬' },
  { code: 'CR', name: 'Costa Rica', flag: '🇨🇷' },
  { code: 'HR', name: 'Croatia', flag: '🇭🇷' },
  { code: 'CU', name: 'Cuba', flag: '🇨🇺' },
  { code: 'CY', name: 'Cyprus', flag: '🇨🇾' },
  { code: 'CZ', name: 'Czech Republic', flag: '🇨🇿' },
  { code: 'DK', name: 'Denmark', flag: '🇩🇰' },
  { code: 'DJ', name: 'Djibouti', flag: '🇩🇯' },
  { code: 'DM', name: 'Dominica', flag: '🇩🇲' },
  { code: 'DO', name: 'Dominican Republic', flag: '🇩🇴' },
  { code: 'EC', name: 'Ecuador', flag: '🇪🇨' },
  { code: 'EG', name: 'Egypt', flag: '🇪🇬' },
  { code: 'SV', name: 'El Salvador', flag: '🇸🇻' },
  { code: 'GQ', name: 'Equatorial Guinea', flag: '🇬🇶' },
  { code: 'ER', name: 'Eritrea', flag: '🇪🇷' },
  { code: 'EE', name: 'Estonia', flag: '🇪🇪' },
  { code: 'SZ', name: 'Eswatini', flag: '🇸🇿' },
  { code: 'ET', name: 'Ethiopia', flag: '🇪🇹' },
  { code: 'FJ', name: 'Fiji', flag: '🇫🇯' },
  { code: 'FI', name: 'Finland', flag: '🇫🇮' },
  { code: 'FR', name: 'France', flag: '🇫🇷' },
  { code: 'GA', name: 'Gabon', flag: '🇬🇦' },
  { code: 'GM', name: 'Gambia', flag: '🇬🇲' },
  { code: 'GE', name: 'Georgia', flag: '🇬🇪' },
  { code: 'DE', name: 'Germany', flag: '🇩🇪' },
  { code: 'GH', name: 'Ghana', flag: '🇬🇭' },
  { code: 'GR', name: 'Greece', flag: '🇬🇷' },
  { code: 'GD', name: 'Grenada', flag: '🇬🇩' },
  { code: 'GT', name: 'Guatemala', flag: '🇬🇹' },
  { code: 'GN', name: 'Guinea', flag: '🇬🇳' },
  { code: 'GW', name: 'Guinea-Bissau', flag: '🇬🇼' },
  { code: 'GY', name: 'Guyana', flag: '🇬🇾' },
  { code: 'HT', name: 'Haiti', flag: '🇭🇹' },
  { code: 'HN', name: 'Honduras', flag: '🇭🇳' },
  { code: 'HU', name: 'Hungary', flag: '🇭🇺' },
  { code: 'IS', name: 'Iceland', flag: '🇮🇸' },
  { code: 'IN', name: 'India', flag: '🇮🇳' },
  { code: 'ID', name: 'Indonesia', flag: '🇮🇩' },
  { code: 'IR', name: 'Iran', flag: '🇮🇷' },
  { code: 'IQ', name: 'Iraq', flag: '🇮🇶' },
  { code: 'IE', name: 'Ireland', flag: '🇮🇪' },
  { code: 'IL', name: 'Israel', flag: '🇮🇱' },
  { code: 'IT', name: 'Italy', flag: '🇮🇹' },
  { code: 'JM', name: 'Jamaica', flag: '🇯🇲' },
  { code: 'JP', name: 'Japan', flag: '🇯🇵' },
  { code: 'JO', name: 'Jordan', flag: '🇯🇴' },
  { code: 'KZ', name: 'Kazakhstan', flag: '🇰🇿' },
  { code: 'KE', name: 'Kenya', flag: '🇰🇪' },
  { code: 'KI', name: 'Kiribati', flag: '🇰🇮' },
  { code: 'KW', name: 'Kuwait', flag: '🇰🇼' },
  { code: 'KG', name: 'Kyrgyzstan', flag: '🇰🇬' },
  { code: 'LA', name: 'Laos', flag: '🇱🇦' },
  { code: 'LV', name: 'Latvia', flag: '🇱🇻' },
  { code: 'LB', name: 'Lebanon', flag: '🇱🇧' },
  { code: 'LS', name: 'Lesotho', flag: '🇱🇸' },
  { code: 'LR', name: 'Liberia', flag: '🇱🇷' },
  { code: 'LY', name: 'Libya', flag: '🇱🇾' },
  { code: 'LI', name: 'Liechtenstein', flag: '🇱🇮' },
  { code: 'LT', name: 'Lithuania', flag: '🇱🇹' },
  { code: 'LU', name: 'Luxembourg', flag: '🇱🇺' },
  { code: 'MG', name: 'Madagascar', flag: '🇲🇬' },
  { code: 'MW', name: 'Malawi', flag: '🇲🇼' },
  { code: 'MY', name: 'Malaysia', flag: '🇲🇾' },
  { code: 'MV', name: 'Maldives', flag: '🇲🇻' },
  { code: 'ML', name: 'Mali', flag: '🇲🇱' },
  { code: 'MT', name: 'Malta', flag: '🇲🇹' },
  { code: 'MH', name: 'Marshall Islands', flag: '🇲🇭' },
  { code: 'MR', name: 'Mauritania', flag: '🇲🇷' },
  { code: 'MU', name: 'Mauritius', flag: '🇲🇺' },
  { code: 'MX', name: 'Mexico', flag: '🇲🇽' },
  { code: 'FM', name: 'Micronesia', flag: '🇫🇲' },
  { code: 'MD', name: 'Moldova', flag: '🇲🇩' },
  { code: 'MC', name: 'Monaco', flag: '🇲🇨' },
  { code: 'MN', name: 'Mongolia', flag: '🇲🇳' },
  { code: 'ME', name: 'Montenegro', flag: '🇲🇪' },
  { code: 'MA', name: 'Morocco', flag: '🇲🇦' },
  { code: 'MZ', name: 'Mozambique', flag: '🇲🇿' },
  { code: 'MM', name: 'Myanmar', flag: '🇲🇲' },
  { code: 'NA', name: 'Namibia', flag: '🇳🇦' },
  { code: 'NR', name: 'Nauru', flag: '🇳🇷' },
  { code: 'NP', name: 'Nepal', flag: '🇳🇵' },
  { code: 'NL', name: 'Netherlands', flag: '🇳🇱' },
  { code: 'NZ', name: 'New Zealand', flag: '🇳🇿' },
  { code: 'NI', name: 'Nicaragua', flag: '🇳🇮' },
  { code: 'NE', name: 'Niger', flag: '🇳🇪' },
  { code: 'NG', name: 'Nigeria', flag: '🇳🇬' },
  { code: 'NO', name: 'Norway', flag: '🇳🇴' },
  { code: 'OM', name: 'Oman', flag: '🇴🇲' },
  { code: 'PK', name: 'Pakistan', flag: '🇵🇰' },
  { code: 'PW', name: 'Palau', flag: '🇵🇼' },
  { code: 'PA', name: 'Panama', flag: '🇵🇦' },
  { code: 'PG', name: 'Papua New Guinea', flag: '🇵🇬' },
  { code: 'PY', name: 'Paraguay', flag: '🇵🇾' },
  { code: 'PE', name: 'Peru', flag: '🇵🇪' },
  { code: 'PH', name: 'Philippines', flag: '🇵🇭' },
  { code: 'PL', name: 'Poland', flag: '🇵🇱' },
  { code: 'PT', name: 'Portugal', flag: '🇵🇹' },
  { code: 'QA', name: 'Qatar', flag: '🇶🇦' },
  { code: 'RO', name: 'Romania', flag: '🇷🇴' },
  { code: 'RU', name: 'Russia', flag: '🇷🇺' },
  { code: 'RW', name: 'Rwanda', flag: '🇷🇼' },
  { code: 'KN', name: 'Saint Kitts and Nevis', flag: '🇰🇳' },
  { code: 'LC', name: 'Saint Lucia', flag: '🇱🇨' },
  { code: 'VC', name: 'Saint Vincent and the Grenadines', flag: '🇻🇨' },
  { code: 'WS', name: 'Samoa', flag: '🇼🇸' },
  { code: 'SM', name: 'San Marino', flag: '🇸🇲' },
  { code: 'ST', name: 'Sao Tome and Principe', flag: '🇸🇹' },
  { code: 'SA', name: 'Saudi Arabia', flag: '🇸🇦' },
  { code: 'SN', name: 'Senegal', flag: '🇸🇳' },
  { code: 'RS', name: 'Serbia', flag: '🇷🇸' },
  { code: 'SC', name: 'Seychelles', flag: '🇸🇨' },
  { code: 'SL', name: 'Sierra Leone', flag: '🇸🇱' },
  { code: 'SG', name: 'Singapore', flag: '🇸🇬' },
  { code: 'SK', name: 'Slovakia', flag: '🇸🇰' },
  { code: 'SI', name: 'Slovenia', flag: '🇸🇮' },
  { code: 'SB', name: 'Solomon Islands', flag: '🇸🇧' },
  { code: 'SO', name: 'Somalia', flag: '🇸🇴' },
  { code: 'ZA', name: 'South Africa', flag: '🇿🇦' },
  { code: 'SS', name: 'South Sudan', flag: '🇸🇸' },
  { code: 'ES', name: 'Spain', flag: '🇪🇸' },
  { code: 'LK', name: 'Sri Lanka', flag: '🇱🇰' },
  { code: 'SD', name: 'Sudan', flag: '🇸🇩' },
  { code: 'SR', name: 'Suriname', flag: '🇸🇷' },
  { code: 'SE', name: 'Sweden', flag: '🇸🇪' },
  { code: 'CH', name: 'Switzerland', flag: '🇨🇭' },
  { code: 'SY', name: 'Syria', flag: '🇸🇾' },
  { code: 'TW', name: 'Taiwan', flag: '🇹🇼' },
  { code: 'TJ', name: 'Tajikistan', flag: '🇹🇯' },
  { code: 'TZ', name: 'Tanzania', flag: '🇹🇿' },
  { code: 'TH', name: 'Thailand', flag: '🇹🇭' },
  { code: 'TL', name: 'Timor-Leste', flag: '🇹🇱' },
  { code: 'TG', name: 'Togo', flag: '🇹🇬' },
  { code: 'TO', name: 'Tonga', flag: '🇹🇴' },
  { code: 'TT', name: 'Trinidad and Tobago', flag: '🇹🇹' },
  { code: 'TN', name: 'Tunisia', flag: '🇹🇳' },
  { code: 'TR', name: 'Turkey', flag: '🇹🇷' },
  { code: 'TM', name: 'Turkmenistan', flag: '🇹🇲' },
  { code: 'TV', name: 'Tuvalu', flag: '🇹🇻' },
  { code: 'UG', name: 'Uganda', flag: '🇺🇬' },
  { code: 'UA', name: 'Ukraine', flag: '🇺🇦' },
  { code: 'AE', name: 'United Arab Emirates', flag: '🇦🇪' },
  { code: 'GB', name: 'United Kingdom', flag: '🇬🇧' },
  { code: 'US', name: 'United States', flag: '🇺🇸' },
  { code: 'UY', name: 'Uruguay', flag: '🇺🇾' },
  { code: 'UZ', name: 'Uzbekistan', flag: '🇺🇿' },
  { code: 'VU', name: 'Vanuatu', flag: '🇻🇺' },
  { code: 'VE', name: 'Venezuela', flag: '🇻🇪' },
  { code: 'VN', name: 'Vietnam', flag: '🇻🇳' },
  { code: 'YE', name: 'Yemen', flag: '🇾🇪' },
  { code: 'ZM', name: 'Zambia', flag: '🇿🇲' },
  { code: 'ZW', name: 'Zimbabwe', flag: '🇿🇼' },
]

const showPwd = ref(false)
const loading = ref(false)
const successMsg = ref('')
const globalError = ref('')
const locationStatus = ref('')

// Country search state
const countrySearch = ref('')
const countryOpen = ref(false)

const filteredCountries = computed(() => {
  const q = countrySearch.value.trim().toLowerCase()
  if (!q) return COUNTRIES.slice(0, 8)
  return COUNTRIES.filter(c => c.name.toLowerCase().includes(q)).slice(0, 10)
})

function selectCountry(c) {
  form.country = c.name
  countrySearch.value = `${c.flag}  ${c.name}`
  countryOpen.value = false
}

function onCountryBlur() {
  setTimeout(() => { countryOpen.value = false }, 150)
}

const form = reactive({
  name: '',
  email: '',
  password: '',
  phone_no: '',
  user_type: '',
  country: '',
  state: '',
  city: '',
  address: '',
  pincode: '',
  location_permission_granted: false,
  latitude: null,
  longitude: null,
})

const errors = reactive({})

function clearErrors() {
  Object.keys(errors).forEach(k => delete errors[k])
  globalError.value = ''
  successMsg.value = ''
}

function handleLocationToggle() {
  if (!form.location_permission_granted) {
    form.latitude = null
    form.longitude = null
    locationStatus.value = ''
    return
  }
  if (!navigator.geolocation) {
    locationStatus.value = 'Geolocation not supported by your browser.'
    form.location_permission_granted = false
    return
  }
  locationStatus.value = 'Detecting location…'
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      form.latitude = pos.coords.latitude
      form.longitude = pos.coords.longitude
      locationStatus.value = `📍 ${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`
    },
    () => {
      locationStatus.value = 'Location access denied.'
      form.location_permission_granted = false
    }
  )
}

async function submitForm() {
  clearErrors()
  loading.value = true

  try {
    const payload = { ...form }
    if (!payload.location_permission_granted) {
      delete payload.latitude
      delete payload.longitude
    }

    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })

    const data = await res.json()

    if (res.status === 201) {
      successMsg.value = `Welcome, ${data.user.name}! Your account is ready. Redirecting to login…`
      setTimeout(() => { window.location.href = '/login' }, 2000)
      return
    }

    if (res.status === 422 && data.errors) {
      Object.entries(data.errors).forEach(([field, msg]) => {
        errors[field] = Array.isArray(msg) ? msg[0] : msg
      })
      return
    }

    if (res.status === 409) {
      globalError.value = data.message
      return
    }

    globalError.value = data.message || 'Something went wrong. Please try again.'

  } catch (e) {
  console.error(e)
  globalError.value = e.message || 'Network error'
  } finally {
    loading.value = false
  }
}

const perks = [
  '🔍 Find parking in seconds',
  '📡 Real-time slot availability',
  '🔒 Secure in-app payments',
  '🗺️ GPS-guided directions',
]

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,400&family=Syne:wght@300;400;500;600&display=swap');
 
/* ── Tokens ── */
.register-page {
  --bg: #f7f4ef;
  --surface: #ffffff;
  --dark: #111118;
  --accent: #c8873a;
  --accent2: #2a5c8f;
  --muted: #7a7a85;
  --border: #ddd9d0;
  --err: #c0392b;
  --ok: #1a7a4a;
  --font-display: 'Cormorant Garamond', Georgia, serif;
  --font-body: 'Syne', 'Segoe UI', sans-serif;
  --radius: 12px;
}
 
* { box-sizing: border-box; margin: 0; padding: 0; }
 
.register-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 380px 1fr;
  font-family: var(--font-body);
  background: var(--bg);
}
 
/* ── Left Panel ── */
.left-panel {
  background: var(--dark);
  position: sticky;
  top: 0;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.left-inner {
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  height: 100%;
  position: relative;
}
.back-link {
  color: rgba(255,255,255,0.35);
  text-decoration: none;
  font-size: 0.78rem;
  letter-spacing: 1px;
  transition: color 0.2s;
  margin-bottom: 40px;
  display: inline-block;
}
.back-link:hover { color: var(--accent); }
 
.brand {
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 600;
  color: #fff;
  margin-bottom: 32px;
}
.brand span { color: var(--accent); }
 
.panel-title {
  font-family: var(--font-display);
  font-size: 2.2rem;
  font-weight: 600;
  line-height: 1.2;
  color: #fff;
  margin-bottom: 36px;
}
.panel-title em {
  font-style: italic;
  color: var(--accent);
}
 
.perks {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.perks li {
  font-size: 0.9rem;
  color: rgba(255,255,255,0.6);
  letter-spacing: 0.3px;
  line-height: 1.5;
}
 
.panel-badge {
  position: absolute;
  bottom: 36px; right: 30px;
  width: 100px; height: 100px;
  opacity: 0.2;
  animation: spin 20s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
 
/* ── Right Panel ── */
.right-panel {
  overflow-y: auto;
  padding: 60px 48px;
  background: var(--bg);
}
.form-wrap {
  max-width: 680px;
  margin: 0 auto;
}
.form-title {
  font-family: var(--font-display);
  font-size: 2.6rem;
  font-weight: 600;
  color: var(--dark);
  margin-bottom: 6px;
}
.form-sub {
  color: var(--muted);
  font-size: 0.9rem;
  margin-bottom: 32px;
}
 
/* Alerts */
.alert {
  padding: 14px 18px;
  border-radius: var(--radius);
  font-size: 0.88rem;
  margin-bottom: 20px;
  line-height: 1.5;
}
.alert-success { background: #e6f4ed; color: var(--ok); border: 1px solid #b6ddc8; }
.alert-error   { background: #fdecea; color: var(--err); border: 1px solid #f5c6c2; }
 
/* Form Grid */
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px 24px;
  margin-bottom: 28px;
}
.field { display: flex; flex-direction: column; gap: 6px; }
.full  { grid-column: 1 / -1; }
.half  { grid-column: span 1; }
 
label {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: var(--muted);
}
 
input[type="text"],
input[type="email"],
input[type="tel"],
input[type="password"],
select {
  width: 100%;
  padding: 12px 14px;
  border: 1.5px solid var(--border);
  border-radius: 8px;
  font-family: var(--font-body);
  font-size: 0.92rem;
  color: var(--dark);
  background: var(--surface);
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  appearance: none;
}
input:focus, select:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(200,135,58,0.12);
}
input.invalid, select.invalid {
  border-color: var(--err);
  box-shadow: 0 0 0 3px rgba(192,57,43,0.08);
}
 
.input-wrap { position: relative; }
.input-wrap input { padding-right: 44px; }
.toggle-pwd {
  position: absolute;
  right: 12px; top: 50%;
  transform: translateY(-50%);
  background: none; border: none;
  cursor: pointer; font-size: 1rem;
  line-height: 1;
}
 
.err {
  font-size: 0.78rem;
  color: var(--err);
  line-height: 1.4;
}
.err ul { margin: 4px 0 0 14px; }
 
/* Location row */
.location-row { gap: 8px; }
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  font-size: 0.88rem;
  color: var(--dark);
  text-transform: none;
  letter-spacing: 0;
  font-weight: 400;
}
.checkbox-label input[type="checkbox"] {
  width: 16px; height: 16px;
  accent-color: var(--accent);
  cursor: pointer;
}
.location-hint {
  font-size: 0.78rem;
  color: var(--accent2);
}
 
/* Submit */
.submit-btn {
  width: 100%;
  padding: 16px;
  background: var(--dark);
  color: #fff;
  border: none;
  border-radius: var(--radius);
  font-family: var(--font-body);
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0.5px;
  cursor: pointer;
  transition: background 0.2s, transform 0.15s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 54px;
}
.submit-btn:hover:not(:disabled) {
  background: var(--accent);
  transform: translateY(-2px);
}
.submit-btn:disabled { opacity: 0.6; cursor: not-allowed; }
 
.spinner {
  width: 20px; height: 20px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  display: inline-block;
}
 
.login-link {
  text-align: center;
  margin-top: 20px;
  font-size: 0.88rem;
  color: var(--muted);
}
.login-link a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 600;
}
.login-link a:hover { text-decoration: underline; }
 
/* Country dropdown */
.country-wrap { position: relative; }
.country-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0; right: 0;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: 8px;
  max-height: 220px;
  overflow-y: auto;
  z-index: 50;
  list-style: none;
  padding: 4px 0;
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
}
.country-dropdown li {
  padding: 9px 14px;
  font-size: 0.88rem;
  color: var(--dark);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: background 0.15s;
}
.country-dropdown li:hover { background: #f5f0e8; }
.country-dropdown li.no-result {
  color: var(--muted);
  cursor: default;
  font-style: italic;
}
.cflag { font-size: 1.1rem; line-height: 1; }
 
/* ── Responsive ── */
@media (max-width: 900px) {
  .register-page { grid-template-columns: 1fr; }
  .left-panel {
    position: static;
    height: auto;
    min-height: unset;
  }
  .left-inner { padding: 32px 24px; }
  .panel-badge { display: none; }
  .right-panel { padding: 40px 24px; }
}
@media (max-width: 540px) {
  .form-grid { grid-template-columns: 1fr; }
  .half { grid-column: 1 / -1; }
}
</style>
