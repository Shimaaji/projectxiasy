using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

public class EventManager : Singleton<EventManager>
{
    private Dictionary<string, UnityAction> eventDic = new();
    public void RegisterEvent(string eventName, UnityAction func)
    {
        if (eventDic.ContainsKey(eventName))
            eventDic[eventName] += func;
        else
        {
            eventDic.Add(eventName, null);
            eventDic[eventName] += func;
        }
    }

    public void UnRegisterEvent(string eventName, UnityAction func)
    {
        if (eventDic.ContainsKey(eventName))
            eventDic[eventName] -= func;
    }

    public void OnEvent(string eventName)
    {
        if (eventDic.ContainsKey(eventName))
            eventDic[eventName]?.Invoke();
    }

    public void RemoveAllEvents()
    {
        eventDic.Clear();
    }

    public void RemoveTargetEvents(string eventName)
    {
        if (eventDic.ContainsKey(eventName))
            eventDic.Remove(eventName);
    }
}
