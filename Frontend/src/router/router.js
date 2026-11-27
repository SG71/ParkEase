import {createRouter, createWebHistory} from "vue-router"

import Home from "@/components/Home.vue";
import Registration from "@/components/login/Registration.vue";
import Login from "@/components/login/Login.vue";
import AdminLogin from "@/components/login/AdminLogin.vue";
import AdminDashboard from "@/components/dashboard/AdminDashboard/AdminDashboard.vue";
import SearchLot from "@/components/dashboard/AdminDashboard/SearchLot.vue";
import SearchUser from "@/components/dashboard/AdminDashboard/SearchUser.vue";
import AllLots from "@/components/dashboard/AdminDashboard/AllLots.vue";
import AllUsers from "@/components/dashboard/AdminDashboard/AllUsers.vue";
import UserDashboard from "@/components/dashboard/UserDashboard/UserDashboard.vue";
import Booking from "@/components/dashboard/UserDashboard/Booking.vue";
import ReleasedRecord from "@/components/dashboard/UserDashboard/ReleasedRecord.vue";
import UserLayout from "@/components/dashboard/UserDashboard/UserLayout.vue";
import MerchantDashboard from "@/components/dashboard/MerchantDashboard.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: "/", component: Home, name: "Home" },
    { path: "/register", component: Registration, name: "Registration" },
    { path: "/login", component: Login, name: "Login" },
    { path: "/adminlogin", component: AdminLogin, name: "AdminLogin" },
    { path: "/admindashboard", component: AdminDashboard, name: "AdminDashboard", meta: { roles: ["A"] } },
    { path: "/searchlot", component: SearchLot, name: "SearchLot", meta: { roles: ["A"] } },
    { path: "/searchuser", component: SearchUser, name: "SearchUser", meta: { roles: ["A"] } },
    { path: "/alllot", component: AllLots, name: "AllLot", meta: { roles: ["A"] } },
    { path: "/alluser", component: AllUsers, name: "AllUsers", meta: { roles: ["A"] } },
    { path: "/merchantdashboard", component: MerchantDashboard, name: "MerchantDashboard", meta: { roles: ["M"] } },
    {
      path: "/userdashboard",
      component: UserLayout,
      meta: { roles: ["U"] },
      children: [
        { path: "", component: UserDashboard, name: "UserDashboard" },
        { path: "booking", component: Booking, name: "Booking" },
        { path: "releasedrecord", component: ReleasedRecord, name: "ReleasedRecord" },
      ],
    },
    { path: "/booking", redirect: { name: "Booking" } },
    { path: "/releasedrecord", redirect: { name: "ReleasedRecord" } },
    { path: "/:pathMatch(.*)*", redirect: { name: "Home" } },
  ]
})

router.beforeEach((to) => {
  if (!to.meta.roles) return true

  const token = localStorage.getItem("access_token")
  let user = null
  try {
    user = JSON.parse(localStorage.getItem("user") || "null")
  } catch {
    localStorage.removeItem("access_token")
    localStorage.removeItem("refresh_token")
    localStorage.removeItem("user")
  }

  if (!token) return { name: "Login", query: { redirect: to.fullPath } }
  if (to.meta.roles.includes(user?.role)) return true

  if (user?.role === "A") return { name: "AdminDashboard" }
  if (user?.role === "U") return { name: "UserDashboard" }
  if (user?.role === "M") return { name: "MerchantDashboard" }
  return { name: "Home" }
})

export default router;