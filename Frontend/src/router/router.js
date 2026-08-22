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

const router = createRouter({
    history : createWebHistory(import.meta.env.BASE_URL),
    routes : [
        {path : "/", component : Home, name : 'Home'},
        {path : "/register", component : Registration, name : 'Registration'},
        {path : "/login", component : Login, name : 'Login'},
        {path : "/adminlogin", component : AdminLogin, name : 'AdminLogin'},
        {path : "/admindashboard", component : AdminDashboard, name : 'AdminDashboard'},
        {path : "/searchlot", component : SearchLot, name : 'SearchLot'},
        {path : "/searchuser", component : SearchUser, name : 'SearchUser'},
        {path : "/alllot", component : AllLots, name : 'AllLot'},
        {path : "/alluser", component : AllUsers, name : 'AllUsers'},
        {path : "/userdashboard", component : UserDashboard, name : "UserDashboard"},
        {path : "/booking", component : Booking, name : "Booking"},
        {path : "/releasedrecord", component : ReleasedRecord, name : "ReleasedRecord"},
    ]
})

export default router;